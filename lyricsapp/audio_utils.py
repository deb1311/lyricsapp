"""
Simple audio utilities to work around pydub Python 3.13 compatibility issues
"""
import subprocess
import json
from pathlib import Path


def get_audio_duration_ms(audio_path: str) -> int:
    """Get audio duration in milliseconds using ffprobe"""
    try:
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            audio_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        duration_seconds = float(data['format']['duration'])
        return int(duration_seconds * 1000)
    except Exception as e:
        raise RuntimeError(f"Failed to get audio duration: {e}")


def convert_to_wav(input_path: str, output_path: str) -> None:
    """Convert audio file to WAV format using ffmpeg"""
    try:
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-acodec', 'pcm_s16le',
            '-ac', '2',
            '-ar', '44100',
            '-y',  # Overwrite output file
            output_path
        ]
        subprocess.run(cmd, capture_output=True, check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to convert audio: {e.stderr.decode()}")
    except Exception as e:
        raise RuntimeError(f"Failed to convert audio: {e}")
