#!/usr/bin/env python3
"""
sync_lyrics.py - Synchronized lyrics display with audio playback using AssemblyAI

Usage:
    python sync_lyrics.py /path/to/song.mp3
    python sync_lyrics.py /path/to/song.mp3 --color --speed 1.2
    python sync_lyrics.py /path/to/song.mp3 --no-play --save-lrc
"""

import argparse
import os
import sys
import time
import json
import threading
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import requests
from dotenv import load_dotenv

# Optional dependencies
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    PYDUB_AVAILABLE = False
    # Fallback to direct ffmpeg usage
    try:
        import audio_utils
        FFMPEG_DIRECT_AVAILABLE = True
    except ImportError:
        FFMPEG_DIRECT_AVAILABLE = False

try:
    from playsound3 import playsound
    PLAYSOUND_AVAILABLE = True
except ImportError:
    PLAYSOUND_AVAILABLE = False

try:
    from rich.console import Console
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False


# Constants
ASSEMBLYAI_BASE_URL = "https://api.assemblyai.com/v2"
UPLOAD_ENDPOINT = f"{ASSEMBLYAI_BASE_URL}/upload"
TRANSCRIPT_ENDPOINT = f"{ASSEMBLYAI_BASE_URL}/transcript"
POLLING_INTERVAL_MS = 1000  # Start with 1 second
MAX_POLLING_INTERVAL_MS = 10000  # Max 10 seconds
POLLING_BACKOFF_FACTOR = 1.5
MAX_RETRIES = 3


class SyncLyricsError(Exception):
    """Base exception for sync_lyrics errors"""
    pass


class AssemblyAIClient:
    """Client for interacting with AssemblyAI API"""
    
    def __init__(self, api_key: str):
        if not api_key:
            raise SyncLyricsError("AssemblyAI API key is required. Set ASSEMBLYAI_API_KEY environment variable.")
        self.api_key = api_key
        self.headers = {"authorization": api_key}
    
    def upload_file(self, file_path: str, show_progress: bool = True) -> str:
        """Upload audio file to AssemblyAI and return upload URL"""
        file_size = os.path.getsize(file_path)
        
        print(f"📤 Uploading {Path(file_path).name} ({file_size / 1024 / 1024:.2f} MB)...")
        
        def read_file_chunks(file_path: str, chunk_size: int = 5242880):  # 5MB chunks
            with open(file_path, 'rb') as f:
                while True:
                    data = f.read(chunk_size)
                    if not data:
                        break
                    yield data
        
        try:
            response = requests.post(
                UPLOAD_ENDPOINT,
                headers=self.headers,
                data=read_file_chunks(file_path),
                timeout=300
            )
            response.raise_for_status()
            upload_url = response.json().get('upload_url')
            
            if not upload_url:
                raise SyncLyricsError("Upload failed: No upload_url in response")
            
            print(f"✅ Upload complete!")
            return upload_url
            
        except requests.exceptions.RequestException as e:
            raise SyncLyricsError(f"Upload failed: {e}")
    
    def create_transcript(self, audio_url: str, language_code: str = "en") -> str:
        """Create transcription request and return transcript ID"""
        
        transcript_request = {
            "audio_url": audio_url,
            "language_code": language_code,
            "punctuate": True,
            "format_text": True,
            "word_boost": [],
            "boost_param": "default"
        }
        
        try:
            response = requests.post(
                TRANSCRIPT_ENDPOINT,
                json=transcript_request,
                headers={**self.headers, "content-type": "application/json"},
                timeout=30
            )
            response.raise_for_status()
            transcript_id = response.json().get('id')
            
            if not transcript_id:
                raise SyncLyricsError("Transcription request failed: No ID in response")
            
            return transcript_id
            
        except requests.exceptions.RequestException as e:
            raise SyncLyricsError(f"Transcription request failed: {e}")
    
    def poll_transcript(self, transcript_id: str) -> Dict:
        """Poll transcript status until complete with exponential backoff"""
        
        polling_endpoint = f"{TRANSCRIPT_ENDPOINT}/{transcript_id}"
        polling_interval = POLLING_INTERVAL_MS / 1000.0
        
        print(f"⏳ Transcribing audio (this may take a few minutes)...")
        
        retry_count = 0
        while retry_count < MAX_RETRIES:
            try:
                response = requests.get(polling_endpoint, headers=self.headers, timeout=30)
                response.raise_for_status()
                transcript_data = response.json()
                status = transcript_data.get('status')
                
                if status == 'completed':
                    print(f"✅ Transcription complete!")
                    return transcript_data
                elif status == 'error':
                    error_msg = transcript_data.get('error', 'Unknown error')
                    raise SyncLyricsError(f"Transcription failed: {error_msg}")
                elif status in ['queued', 'processing']:
                    print(f"   Status: {status}... (waiting {polling_interval:.1f}s)")
                    time.sleep(polling_interval)
                    # Exponential backoff
                    polling_interval = min(
                        polling_interval * POLLING_BACKOFF_FACTOR,
                        MAX_POLLING_INTERVAL_MS / 1000.0
                    )
                    retry_count = 0  # Reset retry count on successful poll
                else:
                    raise SyncLyricsError(f"Unknown status: {status}")
                    
            except requests.exceptions.RequestException as e:
                retry_count += 1
                if retry_count >= MAX_RETRIES:
                    raise SyncLyricsError(f"Polling failed after {MAX_RETRIES} retries: {e}")
                print(f"   Network error, retrying ({retry_count}/{MAX_RETRIES})...")
                time.sleep(2)
        
        raise SyncLyricsError("Transcription polling timeout")


class AudioPlayer:
    """Handle audio playback with precise timing"""
    
    def __init__(self, audio_path: str):
        self.audio_path = audio_path
        self.playback_thread = None
        self.duration_ms = 0
        self.wav_path = None
        self.is_playing = False
        self.stop_flag = threading.Event()
        
        if not PYDUB_AVAILABLE and not FFMPEG_DIRECT_AVAILABLE:
            raise SyncLyricsError(
                "pydub or ffmpeg is required for audio conversion. Install with: pip install pydub\n"
                "Note: For Python 3.13+, pydub may have compatibility issues. FFmpeg fallback will be used."
            )
        
        if not PLAYSOUND_AVAILABLE:
            raise SyncLyricsError(
                "playsound3 is required for playback. Install with: pip install playsound3"
            )
    
    def prepare(self) -> None:
        """Convert audio to WAV format if needed"""
        print(f"🎵 Preparing audio for playback...")
        
        try:
            # Try pydub first
            if PYDUB_AVAILABLE:
                try:
                    audio = AudioSegment.from_file(self.audio_path)
                    self.duration_ms = len(audio)
                    
                    # Convert to WAV for playsound
                    self.wav_path = Path(self.audio_path).with_suffix('.temp.wav')
                    audio.export(
                        self.wav_path,
                        format='wav',
                        parameters=["-ac", "2", "-ar", "44100"]  # Stereo, 44.1kHz
                    )
                except Exception as pydub_error:
                    print(f"   ⚠️  pydub failed ({pydub_error}), using ffmpeg directly...")
                    # Fall back to direct ffmpeg
                    import audio_utils
                    self.duration_ms = audio_utils.get_audio_duration_ms(self.audio_path)
                    self.wav_path = Path(self.audio_path).with_suffix('.temp.wav')
                    audio_utils.convert_to_wav(self.audio_path, str(self.wav_path))
            else:
                # Use ffmpeg directly
                import audio_utils
                self.duration_ms = audio_utils.get_audio_duration_ms(self.audio_path)
                self.wav_path = Path(self.audio_path).with_suffix('.temp.wav')
                audio_utils.convert_to_wav(self.audio_path, str(self.wav_path))
            
            print(f"✅ Audio ready (duration: {self.duration_ms / 1000:.1f}s)")
            
        except Exception as e:
            raise SyncLyricsError(f"Audio preparation failed: {e}")
    
    def _play_audio(self):
        """Internal method to play audio in a thread"""
        try:
            playsound(str(self.wav_path))
        except Exception:
            pass
        finally:
            self.is_playing = False
    
    def play(self) -> Tuple[float, threading.Thread]:
        """Start playback and return (start_time, playback_thread)"""
        try:
            self.is_playing = True
            self.playback_thread = threading.Thread(target=self._play_audio, daemon=True)
            self.playback_thread.start()
            # Small delay to ensure playback has started
            time.sleep(0.05)
            start_time = time.monotonic()
            return start_time, self.playback_thread
        except Exception as e:
            raise SyncLyricsError(f"Playback failed: {e}")
    
    def stop(self) -> None:
        """Stop playback"""
        self.is_playing = False
        self.stop_flag.set()
    
    def cleanup(self) -> None:
        """Clean up temporary files"""
        self.stop()
        
        if self.wav_path and self.wav_path.exists():
            try:
                # Wait a bit for playback to finish
                time.sleep(0.1)
                self.wav_path.unlink()
            except Exception:
                pass


class LyricsSync:
    """Synchronize and display lyrics with audio playback"""
    
    def __init__(self, words: List[Dict], speed: float = 1.0, 
                 line_gap_ms: int = 400, use_color: bool = False):
        self.words = words
        self.speed = speed
        self.line_gap_ms = line_gap_ms
        self.use_color = use_color and RICH_AVAILABLE
        
        if self.use_color:
            self.console = Console()
    
    def _should_break_line(self, current_word: Dict, next_word: Optional[Dict]) -> bool:
        """Determine if we should insert a line break after current word"""
        if not next_word:
            return True
        
        gap_ms = next_word['start'] - current_word['end']
        return gap_ms > self.line_gap_ms
    
    def _format_timestamp(self, ms: int) -> str:
        """Format milliseconds as [MM:SS.mm]"""
        total_seconds = ms / 1000.0
        minutes = int(total_seconds // 60)
        seconds = total_seconds % 60
        return f"[{minutes:02d}:{seconds:05.2f}]"
    
    def _print_word(self, word: Dict, is_current: bool = True) -> None:
        """Print a single word with optional highlighting"""
        text = word['text']
        
        if self.use_color:
            if is_current:
                styled_text = Text(text, style="bold bright_cyan")
            else:
                styled_text = Text(text, style="dim white")
            self.console.print(styled_text, end="")
        else:
            # Simple highlighting with ANSI codes
            if is_current and sys.stdout.isatty():
                print(f"\033[1;36m{text}\033[0m", end="")
            else:
                print(text, end="")
    
    def sync_playback(self, start_time: float, show_timestamps: bool = False) -> None:
        """Synchronize lyrics display with playback"""
        
        print("\n" + "=" * 60)
        print("🎤 Synchronized Lyrics")
        print("=" * 60 + "\n")
        
        current_line_words = []
        
        for i, word in enumerate(self.words):
            # Calculate target time for this word
            target_time = start_time + (word['start'] / 1000.0) / self.speed
            
            # Sleep until it's time to display this word
            sleep_duration = target_time - time.monotonic()
            if sleep_duration > 0:
                time.sleep(sleep_duration)
            
            # Add word to current line
            current_line_words.append(word)
            
            # Check if we should break the line
            next_word = self.words[i + 1] if i + 1 < len(self.words) else None
            should_break = self._should_break_line(word, next_word)
            
            if should_break:
                # Print the complete line
                if show_timestamps and current_line_words:
                    timestamp = self._format_timestamp(current_line_words[0]['start'])
                    print(f"{timestamp} ", end="")
                
                for j, w in enumerate(current_line_words):
                    self._print_word(w, is_current=True)
                    # Add space after word if not punctuation
                    if j < len(current_line_words) - 1:
                        next_text = current_line_words[j + 1]['text']
                        if not next_text.strip() in '.,!?;:"\')':
                            print(" ", end="")
                
                print()  # New line
                current_line_words = []
                sys.stdout.flush()
        
        print("\n" + "=" * 60)
        print("✅ Playback complete!")
        print("=" * 60 + "\n")
    
    def sync_no_playback(self, show_timestamps: bool = False) -> None:
        """Display lyrics with timing but without actual audio playback"""
        start_time = time.monotonic()
        self.sync_playback(start_time, show_timestamps)


def save_lrc(words: List[Dict], output_path: str) -> None:
    """Save lyrics in LRC format (karaoke timing)"""
    
    lines = []
    current_line_words = []
    current_line_start = None
    
    for i, word in enumerate(words):
        if current_line_start is None:
            current_line_start = word['start']
        
        current_line_words.append(word['text'])
        
        # Check if we should break the line
        next_word = words[i + 1] if i + 1 < len(words) else None
        should_break = not next_word or (next_word['start'] - word['end'] > 400)
        
        if should_break:
            # Format timestamp as [mm:ss.xx]
            total_seconds = current_line_start / 1000.0
            minutes = int(total_seconds // 60)
            seconds = total_seconds % 60
            timestamp = f"[{minutes:02d}:{seconds:05.2f}]"
            
            # Join words into line
            line_text = " ".join(current_line_words)
            lines.append(f"{timestamp}{line_text}")
            
            current_line_words = []
            current_line_start = None
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("[ti:Transcribed by AssemblyAI]\n")
        f.write("[by:sync_lyrics.py]\n")
        f.write("\n")
        for line in lines:
            f.write(line + "\n")
    
    print(f"💾 Saved LRC file: {output_path}")


def save_srt(words: List[Dict], output_path: str) -> None:
    """Save lyrics in SRT subtitle format"""
    
    lines = []
    current_line_words = []
    current_line_start = None
    subtitle_index = 1
    
    for i, word in enumerate(words):
        if current_line_start is None:
            current_line_start = word['start']
        
        current_line_words.append(word['text'])
        current_line_end = word['end']
        
        # Check if we should break the line
        next_word = words[i + 1] if i + 1 < len(words) else None
        should_break = not next_word or (next_word['start'] - word['end'] > 400)
        
        if should_break:
            # Format timestamps as HH:MM:SS,mmm
            def format_srt_time(ms):
                total_seconds = ms / 1000.0
                hours = int(total_seconds // 3600)
                minutes = int((total_seconds % 3600) // 60)
                seconds = int(total_seconds % 60)
                milliseconds = int(ms % 1000)
                return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"
            
            start_time = format_srt_time(current_line_start)
            end_time = format_srt_time(current_line_end)
            
            # Join words into line
            line_text = " ".join(current_line_words)
            
            lines.append(f"{subtitle_index}")
            lines.append(f"{start_time} --> {end_time}")
            lines.append(line_text)
            lines.append("")
            
            subtitle_index += 1
            current_line_words = []
            current_line_start = None
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    
    print(f"💾 Saved SRT file: {output_path}")


def main():
    """Main entry point"""
    
    # Load environment variables
    load_dotenv()
    
    # Parse arguments
    parser = argparse.ArgumentParser(
        description="Synchronized lyrics display with audio playback using AssemblyAI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python sync_lyrics.py song.mp3
  python sync_lyrics.py song.mp3 --color --speed 1.2
  python sync_lyrics.py song.mp3 --no-play --save-lrc
  python sync_lyrics.py song.mp3 --line-time-ms 600 --timestamps
        """
    )
    
    parser.add_argument('audio_file', help='Path to audio file (mp3, wav, etc.)')
    parser.add_argument('--no-play', action='store_true', 
                       help='Do not play audio, only show synced lyrics')
    parser.add_argument('--speed', type=float, default=1.0,
                       help='Playback speed multiplier (default: 1.0)')
    parser.add_argument('--color', action='store_true',
                       help='Enable colored output (requires rich)')
    parser.add_argument('--line-time-ms', type=int, default=400,
                       help='Time gap (ms) to break lines (default: 400)')
    parser.add_argument('--save-lrc', action='store_true',
                       help='Save lyrics in LRC format')
    parser.add_argument('--save-srt', action='store_true',
                       help='Save lyrics in SRT subtitle format')
    parser.add_argument('--timestamps', action='store_true',
                       help='Show timestamps before each line')
    parser.add_argument('--language', default='en',
                       help='Language code for transcription (default: en)')
    parser.add_argument('--audio-url', 
                       help='Use remote audio URL instead of uploading file')
    
    args = parser.parse_args()
    
    # Validate audio file
    if not args.audio_url and not os.path.exists(args.audio_file):
        print(f"❌ Error: Audio file not found: {args.audio_file}")
        sys.exit(1)
    
    # Get API key
    api_key = os.getenv('ASSEMBLYAI_API_KEY')
    if not api_key:
        print("❌ Error: ASSEMBLYAI_API_KEY environment variable not set")
        print("   Please set it in your .env file or export it:")
        print("   export ASSEMBLYAI_API_KEY='your-api-key-here'")
        sys.exit(1)
    
    # Warn about data upload
    print("\n⚠️  This app will upload your audio to AssemblyAI for transcription.")
    print("   Press Ctrl+C to cancel, or wait 3 seconds to continue...\n")
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        print("\n❌ Cancelled by user")
        sys.exit(0)
    
    try:
        # Initialize AssemblyAI client
        client = AssemblyAIClient(api_key)
        
        # Upload or use provided URL
        if args.audio_url:
            print(f"🔗 Using remote audio URL: {args.audio_url}")
            audio_url = args.audio_url
        else:
            audio_url = client.upload_file(args.audio_file)
        
        # Create transcription
        transcript_id = client.create_transcript(audio_url, args.language)
        
        # Poll for completion
        transcript_data = client.poll_transcript(transcript_id)
        
        # Extract words
        words = transcript_data.get('words')
        if not words:
            print("❌ Error: No word-level timestamps in transcription response")
            print("   Falling back to full text...")
            full_text = transcript_data.get('text', '')
            print(f"\n{full_text}\n")
            sys.exit(1)
        
        print(f"📝 Transcribed {len(words)} words")
        
        # Save formats if requested
        if args.save_lrc:
            lrc_path = Path(args.audio_file).with_suffix('.lrc')
            save_lrc(words, str(lrc_path))
        
        if args.save_srt:
            srt_path = Path(args.audio_file).with_suffix('.srt')
            save_srt(words, str(srt_path))
        
        # Initialize lyrics sync
        lyrics_sync = LyricsSync(
            words=words,
            speed=args.speed,
            line_gap_ms=args.line_time_ms,
            use_color=args.color
        )
        
        # Play and sync
        if args.no_play:
            print("\n🔇 No-play mode: displaying lyrics with timing simulation\n")
            lyrics_sync.sync_no_playback(show_timestamps=args.timestamps)
        else:
            # Prepare audio player
            player = AudioPlayer(args.audio_file)
            player.prepare()
            
            # Start playback
            print("\n▶️  Starting playback...\n")
            start_time, playback_obj = player.play()
            
            # Sync lyrics
            try:
                lyrics_sync.sync_playback(start_time, show_timestamps=args.timestamps)
            except KeyboardInterrupt:
                print("\n\n⏸️  Playback interrupted by user")
            finally:
                player.stop()
                player.cleanup()
        
    except SyncLyricsError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
