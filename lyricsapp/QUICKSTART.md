# Quick Start Guide

## ✅ Installation Complete!

Your sync_lyrics app is ready to use. Here's how to get started:

### Prerequisites Check

✅ Python 3.x installed  
✅ FFmpeg installed and in PATH  
✅ All dependencies installed  
✅ AssemblyAI API key configured  

### Basic Usage

```bash
# Transcribe and play a song with synchronized lyrics
python sync_lyrics.py path/to/your/song.mp3

# With colored output (recommended!)
python sync_lyrics.py path/to/your/song.mp3 --color

# Test without playing audio (just show timing)
python sync_lyrics.py path/to/your/song.mp3 --no-play --timestamps

# Save lyrics as LRC file (karaoke format)
python sync_lyrics.py path/to/your/song.mp3 --save-lrc

# Save lyrics as SRT file (subtitle format)
python sync_lyrics.py path/to/your/song.mp3 --save-srt
```

### Example Workflow

1. **Get an audio file** - Any format supported by FFmpeg (MP3, WAV, FLAC, M4A, etc.)

2. **Run the app**:
   ```bash
   python sync_lyrics.py mysong.mp3 --color --save-lrc
   ```

3. **What happens**:
   - ✅ Uploads audio to AssemblyAI
   - ✅ Transcribes with word-level timestamps
   - ✅ Converts audio to WAV for playback
   - ✅ Plays audio and displays synchronized lyrics
   - ✅ Saves LRC file for karaoke apps

### Advanced Options

```bash
# Adjust playback speed (1.5x faster)
python sync_lyrics.py song.mp3 --speed 1.5 --color

# Change line break threshold (longer pauses = new line)
python sync_lyrics.py song.mp3 --line-time-ms 600

# Use a remote audio URL (no upload needed)
python sync_lyrics.py dummy.mp3 --audio-url "https://example.com/song.mp3"

# Transcribe in Spanish
python sync_lyrics.py cancion.mp3 --language es --color
```

### Troubleshooting

**"No module named 'pyaudioop'"** (Python 3.13+)
- ✅ Already handled! The app will automatically use ffmpeg directly as a fallback

**"FFmpeg not found"**
- Install FFmpeg: `choco install ffmpeg` (Windows) or `brew install ffmpeg` (macOS)

**"API key not found"**
- Make sure `.env` file exists with `ASSEMBLYAI_API_KEY=your_key_here`

**Lyrics appear too early/late**
- This is normal - there's slight system latency
- The app uses monotonic clock for best precision

### Testing with a Sample

If you don't have an audio file, you can:
1. Download a short audio clip (10-30 seconds)
2. Or use a YouTube video and extract audio with: `yt-dlp -x --audio-format mp3 URL`

### Output Formats

**LRC Format** (Karaoke):
```lrc
[00:00.12]yesterday all my troubles seemed so far away
[00:05.43]now it looks as though they're here to stay
```

**SRT Format** (Subtitles):
```srt
1
00:00:00,120 --> 00:00:05,200
yesterday all my troubles seemed so far away

2
00:00:05,430 --> 00:00:10,650
now it looks as though they're here to stay
```

### Next Steps

1. Try it with a short audio file first (10-30 seconds)
2. Experiment with `--color` and `--timestamps` flags
3. Save LRC files to use with karaoke apps
4. Adjust `--line-time-ms` to improve line breaks

### Need Help?

- Check `README.md` for full documentation
- Run `python sync_lyrics.py --help` for all options
- Make sure FFmpeg is installed: `ffmpeg -version`

---

**Ready to go!** 🎤🎵

Try: `python sync_lyrics.py your_song.mp3 --color --timestamps`
