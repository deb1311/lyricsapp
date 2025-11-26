# 🎤 Sync Lyrics - Project Summary

## ✅ What Was Built

A complete Python command-line application that:

1. **Uploads audio files** to AssemblyAI for transcription
2. **Requests word-level timestamps** for precise synchronization
3. **Plays audio locally** using cross-platform libraries
4. **Displays synchronized lyrics** in real-time using monotonic clock timing
5. **Exports to multiple formats** (LRC karaoke, SRT subtitles)
6. **Supports multiple languages** via AssemblyAI
7. **Handles Python 3.13 compatibility** with automatic fallback to direct ffmpeg usage

## 📁 Project Structure

```
f:/lyricsapp/
├── sync_lyrics.py          # Main application (590 lines)
├── audio_utils.py          # FFmpeg wrapper for Python 3.13 compatibility
├── test_sync_lyrics.py     # Installation verification script
├── demo_usage.py           # Usage examples and system check
├── requirements.txt        # Python dependencies
├── .env                    # API key configuration (your key is set!)
├── .gitignore             # Git ignore rules
├── README.md              # Comprehensive documentation
└── QUICKSTART.md          # Quick start guide
```

## 🎯 Key Features Implemented

### Core Functionality
- ✅ AssemblyAI integration with word-level timestamps
- ✅ Exponential backoff polling for transcription status
- ✅ Chunked file upload (5MB chunks)
- ✅ Precise timing using `time.monotonic()`
- ✅ Cross-platform audio playback (playsound3)
- ✅ Audio format conversion via FFmpeg

### User Experience
- ✅ Colored terminal output (Rich library)
- ✅ Progress indicators and status updates
- ✅ Timestamps display option
- ✅ Customizable line breaks (silence threshold)
- ✅ Speed control (playback multiplier)
- ✅ No-play mode for testing

### Export Formats
- ✅ LRC (karaoke format with timestamps)
- ✅ SRT (subtitle format)

### Error Handling
- ✅ Network retry logic (3 retries)
- ✅ Graceful fallbacks (pydub → ffmpeg direct)
- ✅ Clear error messages
- ✅ Keyboard interrupt handling
- ✅ Automatic cleanup of temporary files

### Python 3.13 Compatibility
- ✅ Automatic detection of pydub issues
- ✅ Fallback to direct ffmpeg usage
- ✅ audio_utils.py wrapper for ffmpeg commands

## 🔧 Technical Implementation

### Timing Mechanism
```python
# Record playback start
start_time = time.monotonic()

# For each word
for word in words:
    target_time = start_time + (word['start'] / 1000.0) / speed
    sleep_duration = target_time - time.monotonic()
    if sleep_duration > 0:
        time.sleep(sleep_duration)
    print(word['text'])
```

### AssemblyAI Integration
1. Upload file to `/v2/upload` endpoint
2. Create transcript with `punctuate=True`, `format_text=True`
3. Poll `/v2/transcript/{id}` with exponential backoff
4. Extract `words` array with `text`, `start`, `end` fields

### Audio Pipeline
1. Load audio file (any format FFmpeg supports)
2. Convert to 16-bit PCM WAV, 44.1kHz, stereo
3. Play in background thread
4. Sync lyrics to playback using monotonic clock

## 📦 Dependencies

```
requests==2.31.0          # HTTP requests to AssemblyAI
python-dotenv==1.0.0      # Environment variable management
pydub==0.25.1             # Audio file manipulation
pydub-stubs==0.25.1.0     # Type hints for pydub
playsound3==3.3.0         # Cross-platform audio playback
rich==13.7.0              # Terminal styling and colors
tqdm==4.66.1              # Progress bars
```

**External Dependencies:**
- FFmpeg (for audio conversion)

## 🚀 Usage Examples

### Basic
```bash
python sync_lyrics.py song.mp3
```

### Recommended
```bash
python sync_lyrics.py song.mp3 --color --timestamps
```

### Full Featured
```bash
python sync_lyrics.py song.mp3 --color --timestamps --save-lrc --save-srt --speed 1.0
```

### Testing (No Playback)
```bash
python sync_lyrics.py song.mp3 --no-play --timestamps
```

## ✅ System Status

- ✅ **API Key**: Configured (80f13a5a...9540)
- ✅ **FFmpeg**: Installed and working
- ✅ **Python**: 3.13 (with compatibility handling)
- ✅ **Dependencies**: All installed
- ✅ **Ready to use!**

## 🎯 How to Use

1. **Get an audio file** (MP3, WAV, FLAC, M4A, etc.)
2. **Run the command**:
   ```bash
   python sync_lyrics.py your_song.mp3 --color
   ```
3. **Wait for transcription** (1-3 minutes depending on file length)
4. **Watch synchronized lyrics** appear as the song plays!

## 📝 What Happens When You Run It

1. **Upload Phase** (~10-30 seconds)
   - Uploads your audio to AssemblyAI
   - Shows progress with file size

2. **Transcription Phase** (~1-3 minutes)
   - AssemblyAI processes the audio
   - Polls status every 1-10 seconds (exponential backoff)
   - Shows status updates

3. **Preparation Phase** (~5-10 seconds)
   - Converts audio to WAV format
   - Prepares for playback

4. **Playback Phase** (song duration)
   - Plays audio
   - Displays lyrics in perfect sync
   - Each word appears exactly when spoken/sung

5. **Cleanup**
   - Removes temporary WAV file
   - Saves LRC/SRT if requested

## 🎨 Output Example

```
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

## 🔍 Troubleshooting

All common issues are handled:
- Python 3.13 pydub compatibility → Auto-fallback to ffmpeg
- Missing FFmpeg → Clear error message
- Network issues → Retry logic (3 attempts)
- Keyboard interrupt → Graceful cleanup
- Missing API key → Helpful error message

## 📚 Documentation

- **README.md**: Full documentation with all features
- **QUICKSTART.md**: Quick start guide
- **demo_usage.py**: Interactive usage examples
- **test_sync_lyrics.py**: System verification

## 🎉 Ready to Go!

Everything is set up and ready to use. Just provide an audio file and run:

```bash
python sync_lyrics.py your_audio_file.mp3 --color --timestamps
```

Enjoy your karaoke-style synchronized lyrics! 🎤🎵
