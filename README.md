# Qwen3-ASR STT for Home Assistant

A custom Home Assistant integration that provides Speech-to-Text (STT) functionality using Alibaba's Qwen3-ASR model via MLX-Audio.

## Features

- **Local Processing**: All speech recognition happens locally on your Mac with Apple Silicon
- **High Performance**: Optimized for Apple Silicon using MLX framework
- **Multiple Languages**: Supports Chinese, English, Japanese, and Korean
- **Configurable Models**: Choose between 0.6B (fast) or 1.7B (accurate) models
- **Auto Language Detection**: Automatically detect language or manually specify
- **Easy Configuration**: Simple config flow UI in Home Assistant

## Requirements

- Home Assistant 2026.1.0 or later
- Mac with Apple Silicon (M1/M2/M3) running Qwen3-ASR API server
- Python 3.10+ on the API server

## Installation

### 1. Install the API Server

First, set up the Qwen3-ASR API server on your Mac:

```bash
# Create virtual environment
python3 -m venv ~/qwen3-asr-env
source ~/qwen3-asr-env/bin/activate

# Install dependencies
pip install mlx-audio flask

# The server will automatically download the model on first use
```

### 2. Install the Integration

#### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the menu (⋮) in the top right
4. Select "Custom repositories"
5. Add this repository URL: `https://github.com/nichwang88/ha-qwen3-asr`
6. Select category "Integration"
7. Click "Add"
8. Find "Qwen3-ASR STT" in HACS and click "Download"
9. Restart Home Assistant

#### Manual Installation

1. Download the `custom_components/qwen3_asr` folder
2. Copy it to your Home Assistant's `custom_components` directory
3. Restart Home Assistant

### 3. Configure the Integration

1. Go to Settings → Devices & Services
2. Click "+ Add Integration"
3. Search for "Qwen3-ASR STT"
4. Enter your configuration:
   - **Host**: IP address or hostname of the API server (default: localhost)
   - **Port**: Port number (default: 7862)
   - **Model Size**: Choose 0.6B (fast) or 1.7B (accurate)
   - **Default Language**: Choose auto, zh-CN, en-US, ja-JP, or ko-KR
   - **Timeout**: Request timeout in seconds (default: 30)

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| Host | API server hostname or IP | localhost |
| Port | API server port | 7862 |
| Model Size | 0.6B (fast) or 1.7B (accurate) | 0.6B |
| Default Language | auto, zh-CN, en-US, ja-JP, ko-KR | auto |
| Timeout | Request timeout in seconds | 30 |

## Usage

Once configured, the integration will appear as an STT provider in Home Assistant. You can use it with:

- **Voice Assistants**: Select "Qwen3-ASR STT" in your Assist pipeline configuration
- **Automations**: Use the `stt.process` service
- **Scripts**: Process audio files or streams

### Example: Voice Assistant Pipeline

1. Go to Settings → Voice assistants
2. Click on your assistant
3. Set "Speech-to-text" to "Qwen3-ASR STT"
4. Save changes

## Supported Languages

- **Chinese (Simplified)**: zh-CN, zh
- **English**: en-US, en
- **Japanese**: ja-JP, ja
- **Korean**: ko-KR, ko
- **Auto-detect**: auto (default)

## Model Information

### Qwen3-ASR 0.6B (Fast)
- Model: `mlx-community/Qwen3-ASR-0.6B-8bit`
- Size: ~600MB
- Speed: Faster inference
- Best for: Real-time applications

### Qwen3-ASR 1.7B (Accurate)
- Model: `mlx-community/Qwen3-ASR-1.7B-8bit`
- Size: ~1.5GB
- Speed: Slower but more accurate
- Best for: Accuracy-critical applications

## Troubleshooting

### Integration can't connect to server

- Verify the Qwen3-ASR API server is running
- Check host and port configuration
- Ensure firewall allows connections
- Test with: `curl http://localhost:7862/health`

### Audio not being recognized

- Check the service logs in Home Assistant
- Verify the audio format is supported (WAV with PCM codec)
- Try increasing the timeout value
- Check the Qwen3-ASR server logs

### Server logs location

- Service logs: `~/qwen3-asr.log`
- Error logs: `~/qwen3-asr.error.log`

## Development

This integration is based on the Home Assistant STT platform API. Contributions are welcome!

### Project Structure

```
custom_components/qwen3_asr/
├── __init__.py          # Integration setup
├── config_flow.py       # Configuration UI
├── const.py            # Constants and defaults
├── manifest.json       # Integration metadata
├── stt.py             # STT provider implementation
├── strings.json       # UI strings
└── translations/      # Localization files
    ├── en.json        # English
    └── zh-Hans.json   # Simplified Chinese
```

## Credits

- **Qwen3-ASR Model**: Alibaba Cloud
- **MLX Framework**: Apple
- **MLX-Audio Library**: Community implementation

## License

MIT License - See LICENSE file for details

## Links

- [Home Assistant](https://www.home-assistant.io/)
- [MLX-Audio](https://github.com/Blaizzy/mlx-audio)
- [Qwen3-ASR Model](https://huggingface.co/collections/Qwen/qwen3-asr-67a98a4e1a25db3de7bb7e13)
- [Issue Tracker](https://github.com/nichwang88/ha-qwen3-asr/issues)
