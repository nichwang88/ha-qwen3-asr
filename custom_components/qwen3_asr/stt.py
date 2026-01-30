"""Support for Qwen3-ASR STT speech-to-text service."""
from __future__ import annotations

import asyncio
import io
import logging
import wave
from collections.abc import AsyncIterable
from typing import Any

import aiohttp

from homeassistant.components.stt import (
    AudioBitRates,
    AudioChannels,
    AudioCodecs,
    AudioFormats,
    AudioSampleRates,
    SpeechMetadata,
    SpeechResult,
    SpeechResultState,
    SpeechToTextEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_MODEL,
    CONF_TIMEOUT,
    CONF_LANGUAGE,
    DEFAULT_MODEL,
    DEFAULT_TIMEOUT,
    DEFAULT_LANGUAGE,
    DOMAIN,
    LANGUAGE_MAP,
    SUPPORTED_LANGUAGES,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Qwen3-ASR STT speech platform via config entry."""
    host = config_entry.data[CONF_HOST]
    port = config_entry.data[CONF_PORT]
    model = config_entry.data.get(CONF_MODEL, DEFAULT_MODEL)
    language = config_entry.data.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
    timeout = config_entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)

    session = async_get_clientsession(hass)
    base_url = f"http://{host}:{port}"

    async_add_entities(
        [Qwen3ASRProvider(hass, base_url, session, model, language, timeout, config_entry)]
    )


class Qwen3ASRProvider(SpeechToTextEntity):
    """Qwen3-ASR STT provider using MLX-Audio."""

    def __init__(
        self,
        hass: HomeAssistant,
        base_url: str,
        session: aiohttp.ClientSession,
        default_model: str,
        default_language: str,
        default_timeout: int,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize Qwen3-ASR STT provider."""
        self.hass = hass
        self._base_url = base_url
        self._session = session
        self._default_model = default_model
        self._default_language = default_language
        self._default_timeout = default_timeout
        self._config_entry = config_entry
        self._attr_name = "Qwen3-ASR STT"
        self._attr_unique_id = f"{DOMAIN}_{config_entry.entry_id}"

    @property
    def supported_languages(self) -> list[str]:
        """Return a list of supported languages."""
        return SUPPORTED_LANGUAGES

    @property
    def supported_formats(self) -> list[AudioFormats]:
        """Return a list of supported formats."""
        return [AudioFormats.WAV]

    @property
    def supported_codecs(self) -> list[AudioCodecs]:
        """Return a list of supported codecs."""
        return [AudioCodecs.PCM]

    @property
    def supported_bit_rates(self) -> list[AudioBitRates]:
        """Return a list of supported bit rates."""
        return [AudioBitRates.BITRATE_16]

    @property
    def supported_sample_rates(self) -> list[AudioSampleRates]:
        """Return a list of supported sample rates."""
        return [
            AudioSampleRates.SAMPLERATE_16000,
            AudioSampleRates.SAMPLERATE_22000,
            AudioSampleRates.SAMPLERATE_44100,
            AudioSampleRates.SAMPLERATE_48000,
        ]

    @property
    def supported_channels(self) -> list[AudioChannels]:
        """Return a list of supported channels."""
        return [AudioChannels.CHANNEL_MONO, AudioChannels.CHANNEL_STEREO]

    async def async_process_audio_stream(
        self, metadata: SpeechMetadata, stream: AsyncIterable[bytes]
    ) -> SpeechResult:
        """Process an audio stream to STT service."""
        # Read audio data from async iterable stream
        audio_chunks = []
        async for chunk in stream:
            audio_chunks.append(chunk)

        audio_data = b"".join(audio_chunks)

        if not audio_data:
            _LOGGER.error("No audio data received from stream")
            return SpeechResult("", SpeechResultState.ERROR)

        _LOGGER.debug(
            "Received audio: %d bytes, format=%s, language=%s, codec=%s, sample_rate=%s",
            len(audio_data),
            metadata.format,
            metadata.language,
            metadata.codec,
            metadata.sample_rate,
        )

        # Get model and timeout from config
        model = self._default_model
        timeout = self._default_timeout

        # Determine language to use
        # Priority: metadata language -> config default language -> auto
        language = metadata.language or self._default_language

        # Map language code to Qwen3-ASR format
        qwen_language = LANGUAGE_MAP.get(language, None)

        # Check if audio data is raw PCM (no WAV header)
        # WAV files start with "RIFF", raw PCM starts with audio samples
        if not audio_data.startswith(b"RIFF") and metadata.codec == AudioCodecs.PCM:
            _LOGGER.debug("Converting raw PCM to WAV format")
            # Convert raw PCM to WAV format
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, "wb") as wav_file:
                # Set WAV parameters
                wav_file.setnchannels(
                    1 if metadata.channel == AudioChannels.CHANNEL_MONO else 2
                )
                wav_file.setsampwidth(2)  # 16-bit = 2 bytes
                wav_file.setframerate(int(metadata.sample_rate))
                wav_file.writeframes(audio_data)

            audio_data = wav_buffer.getvalue()
            _LOGGER.debug("Converted to WAV format, size: %d bytes", len(audio_data))

        # Prepare multipart form data for Qwen3-ASR API
        data = aiohttp.FormData()
        data.add_field(
            "audio",
            audio_data,
            filename="audio.wav",
            content_type="audio/wav",
        )
        data.add_field("model", model)

        # Add language if specified (not auto-detect)
        if qwen_language:
            data.add_field("language", qwen_language)

        # Call Qwen3-ASR STT API
        url = f"{self._base_url}/api/stt"

        try:
            async with asyncio.timeout(timeout):
                async with self._session.post(url, data=data) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        _LOGGER.error(
                            "Qwen3-ASR error: %s - %s", response.status, error_text
                        )
                        return SpeechResult("", SpeechResultState.ERROR)

                    result = await response.json()
                    text = result.get("text", "").strip()

                    if text:
                        _LOGGER.debug("Qwen3-ASR result: %s", text)
                        return SpeechResult(text, SpeechResultState.SUCCESS)
                    else:
                        _LOGGER.warning("Qwen3-ASR returned empty text")
                        return SpeechResult("", SpeechResultState.ERROR)

        except asyncio.TimeoutError:
            _LOGGER.error("Timeout calling Qwen3-ASR service")
            return SpeechResult("", SpeechResultState.ERROR)
        except aiohttp.ClientError as err:
            _LOGGER.error("Error calling Qwen3-ASR service: %s", err)
            return SpeechResult("", SpeechResultState.ERROR)
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.exception("Unexpected error in Qwen3-ASR: %s", err)
            return SpeechResult("", SpeechResultState.ERROR)
