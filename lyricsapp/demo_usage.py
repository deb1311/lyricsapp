"""
demo_usage.py - Demonstrates how to use sync_lyrics.py

This script shows example usage patterns for the sync_lyrics application.
"""

import os
import sys

def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")

def main():
    print_header("Sync Lyrics - Usage Examples")
    
    print("This application transcribes audio files using AssemblyAI and displays")
    print("synchronized lyrics in real-time during playback.\n")
    
    print("📋 BASIC USAGE:\n")
    print("  python sync_lyrics.py path/to/song.mp3")
    print("  → Uploads, transcribes, and plays with synced lyrics\n")
    
    print("🎨 WITH COLOR (RECOMMENDED):\n")
    print("  python sync_lyrics.py song.mp3 --color")
    print("  → Beautiful colored output with highlighting\n")
    
    print("🔇 NO PLAYBACK (TESTING):\n")
    print("  python sync_lyrics.py song.mp3 --no-play --timestamps")
    print("  → Shows lyrics with timing but doesn't play audio\n")
    
    print("💾 SAVE FORMATS:\n")
    print("  python sync_lyrics.py song.mp3 --save-lrc")
    print("  → Saves lyrics in LRC karaoke format")
    print("\n  python sync_lyrics.py song.mp3 --save-srt")
    print("  → Saves lyrics in SRT subtitle format\n")
    
    print("⚡ SPEED CONTROL:\n")
    print("  python sync_lyrics.py song.mp3 --speed 1.5 --color")
    print("  → Plays at 1.5x speed with adjusted timing\n")
    
    print("🌍 LANGUAGE SUPPORT:\n")
    print("  python sync_lyrics.py cancion.mp3 --language es")
    print("  → Transcribes in Spanish\n")
    
    print("🔗 REMOTE AUDIO:\n")
    print("  python sync_lyrics.py dummy.mp3 --audio-url 'https://example.com/song.mp3'")
    print("  → Uses remote URL instead of uploading\n")
    
    print("⚙️  ADVANCED:\n")
    print("  python sync_lyrics.py song.mp3 --color --timestamps --save-lrc --line-time-ms 600")
    print("  → Full featured: color, timestamps, save LRC, custom line breaks\n")
    
    print_header("Quick Test")
    
    print("To test the app, you need:")
    print("  1. An audio file (MP3, WAV, FLAC, M4A, etc.)")
    print("  2. AssemblyAI API key in .env file")
    print("  3. FFmpeg installed\n")
    
    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('ASSEMBLYAI_API_KEY')
    if api_key:
        print("✅ API key is configured")
    else:
        print("❌ API key not found - set ASSEMBLYAI_API_KEY in .env file")
    
    # Check for FFmpeg
    import subprocess
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=2)
        if result.returncode == 0:
            print("✅ FFmpeg is installed")
        else:
            print("❌ FFmpeg not working properly")
    except:
        print("❌ FFmpeg not found - install it first")
    
    print("\n" + "=" * 70)
    print("\n💡 TIP: Start with a short audio file (10-30 seconds) for testing!\n")
    print("Example:")
    print("  python sync_lyrics.py short_song.mp3 --color --timestamps\n")

if __name__ == '__main__':
    main()
