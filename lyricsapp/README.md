# Sync Lyrics - AI-Powered Karaoke-Style Lyrics Display

A Python command-line application that transcribes audio files using AssemblyAI's word-level timestamps and displays synchronized lyrics in real-time during playback, creating a karaoke-like experience in your terminal.

## Features

✨ **Word-Level Synchronization** - Each word appears exactly when it's spoken/sung  
🎵 **Audio Playback** - Plays audio with precise timing using monotonic clock  
🎨 **Colored Output** - Beautiful terminal styling with Rich library  
⚡ **Speed Control** - Adjust playback speed while maintaining sync  
💾 **Export Formats** - Save as LRC (karaoke) or SRT (subtitle) files  
🌍 **Multi-Language** - Support for multiple languages via AssemblyAI  
📊 **Progress Tracking** - Real-time transcription progress updates  

## Requirements

- Python 3.7+
- AssemblyAI API key (get one at [assemblyai.com](https://www.assemblyai.com))
- FFmpeg (for audio format conversion)

### Installing FFmpeg

**Windows:**
```bash
# Using Chocolatey
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg  # Debian/Ubuntu
sudo yum install ffmpeg      # CentOS/RHEL
```

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key:**
   
   Create a `.env` file in the project directory:
   ```bash
   ASSEMBLYAI_API_KEY=your_api_key_here
   ```
   
   Or export it as an environment variable:
   ```bash
   # Windows (PowerShell)
   $env:ASSEMBLYAI_API_KEY="your_api_key_here"
   
   # macOS/Linux
   export ASSEMBLYAI_API_KEY="your_api_key_here"
   ```

## Usage

### Basic Usage

```bash
python sync_lyrics.py path/to/song.mp3
```

This will:
1. Upload your audio to AssemblyAI
2. Transcribe with word-level timestamps
3. Play the audio and display synchronized lyrics

### Advanced Options

```bash
# Enable colored output
python sync_lyrics.py song.mp3 --color

# Adjust playback speed (1.5x faster)
python sync_lyrics.py song.mp3 --speed 1.5

# Display without playing audio (testing mode)
python sync_lyrics.py song.mp3 --no-play

# Show timestamps before each line
python sync_lyrics.py song.mp3 --timestamps --color

# Save lyrics as LRC file (karaoke format)
python sync_lyrics.py song.mp3 --save-lrc

# Save lyrics as SRT file (subtitle format)
python sync_lyrics.py song.mp3 --save-srt

# Adjust line break threshold (600ms silence)
python sync_lyrics.py song.mp3 --line-time-ms 600

# Use remote audio URL (no upload needed)
python sync_lyrics.py dummy.mp3 --audio-url "https://example.com/song.mp3"

# Transcribe in Spanish
python sync_lyrics.py cancion.mp3 --language es
```

### All Options

| Option | Description | Default |
|--------|-------------|---------|
| `audio_file` | Path to audio file (required) | - |
| `--no-play` | Don't play audio, only show synced lyrics | `false` |
| `--speed FLOAT` | Playback speed multiplier | `1.0` |
| `--color` | Enable colored terminal output | `false` |
| `--line-time-ms INT` | Silence threshold for line breaks (ms) | `400` |
| `--save-lrc` | Save lyrics in LRC karaoke format | `false` |
| `--save-srt` | Save lyrics in SRT subtitle format | `false` |
| `--timestamps` | Show timestamps before each line | `false` |
| `--language CODE` | Language code for transcription | `en` |
| `--audio-url URL` | Use remote audio URL instead of file | - |

## Example Output

```
📤 Uploading song.mp3 (4.23 MB)...
✅ Upload complete!
⏳ Transcribing audio (this may take a few minutes)...
   Status: processing... (waiting 1.0s)
   Status: processing... (waiting 1.5s)
✅ Transcription complete!
📝 Transcribed 342 words
🎵 Preparing audio for playback...
✅ Audio ready (duration: 180.5s)

▶️  Starting playback...

============================================================
🎤 Synchronized Lyrics
============================================================

[00:00.12] yesterday all my troubles seemed so far away
[00:05.43] now it looks as though they're here to stay
[00:10.87] oh I believe in yesterday

============================================================
✅ Playback complete!
============================================================
```

## Supported Audio Formats

The app supports any format that FFmpeg can decode:
- MP3
- WAV
- FLAC
- M4A
- OGG
- AAC
- WMA
- And many more...

## How It Works

1. **Upload**: Audio file is uploaded to AssemblyAI's servers
2. **Transcribe**: AssemblyAI processes the audio and returns word-level timestamps
3. **Prepare**: Audio is converted to WAV format for precise playback
4. **Sync**: Uses `time.monotonic()` for accurate timing:
   - Records playback start time (`t0`)
   - For each word, calculates target time: `t0 + (word_start_ms / 1000) / speed`
   - Sleeps until target time, then displays the word
5. **Display**: Words appear in sync with audio, with line breaks at natural pauses

## Troubleshooting

### "pydub.exceptions.CouldntDecodeError"
- Install FFmpeg (see Requirements section above)
- Ensure FFmpeg is in your system PATH

### "simpleaudio not found" or playback issues
- On Linux, install: `sudo apt-get install python3-dev libasound2-dev`
- On Windows, ensure you have Visual C++ redistributables

### "No word-level timestamps in transcription"
- Some very short audio files may not return word-level data
- Try with a longer audio file (>10 seconds)
- Check that your API key has access to word-level timestamps

### Lyrics appear too early or too late
- There may be slight playback latency on some systems
- The app uses monotonic clock for precision, but hardware latency varies
- Try adjusting `--line-time-ms` to improve line breaking

## Privacy & Security

⚠️ **Important**: This app uploads your audio files to AssemblyAI's servers for transcription. 

- Audio is transmitted over HTTPS
- AssemblyAI's privacy policy applies to uploaded content
- API keys are loaded from environment variables (never hardcoded)
- Temporary WAV files are cleaned up after playback

## Export Formats

### LRC Format (Karaoke)
```lrc
[ti:Transcribed by AssemblyAI]
[by:sync_lyrics.py]

[00:00.12]yesterday all my troubles seemed so far away
[00:05.43]now it looks as though they're here to stay
```

### SRT Format (Subtitles)
```srt
1
00:00:00,120 --> 00:00:05,200
yesterday all my troubles seemed so far away

2
00:00:05,430 --> 00:00:10,650
now it looks as though they're here to stay
```

## Language Support

AssemblyAI supports many languages. Use the `--language` flag with the appropriate code:

- `en` - English (default)
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `nl` - Dutch
- `ja` - Japanese
- `zh` - Chinese
- `ko` - Korean
- And many more...

See [AssemblyAI's language documentation](https://www.assemblyai.com/docs/concepts/supported-languages) for the full list.

## Testing

To test with a short audio clip without playing:

```bash
python sync_lyrics.py test_audio.mp3 --no-play --timestamps --color
```

This will show you the transcribed lyrics with timing information without actually playing the audio.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

MIT License - feel free to use this code for any purpose.

## Credits

- Transcription powered by [AssemblyAI](https://www.assemblyai.com)
- Audio processing with [pydub](https://github.com/jiaaro/pydub)
- Playback with [simpleaudio](https://github.com/hamiltron/py-simple-audio)
- Terminal styling with [Rich](https://github.com/Textualize/rich)

## Acknowledgments

Built as a demonstration of precise audio-text synchronization using AI transcription and monotonic clock timing.
