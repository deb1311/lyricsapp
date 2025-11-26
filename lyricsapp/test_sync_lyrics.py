"""
test_sync_lyrics.py - Simple test script for sync_lyrics.py

This script helps verify the installation and basic functionality.
"""

import os
import sys
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...\n")
    
    dependencies = {
        'requests': 'requests',
        'dotenv': 'python-dotenv',
        'pydub': 'pydub',
        'playsound3': 'playsound3',
        'rich': 'rich (optional)',
        'tqdm': 'tqdm (optional)'
    }
    
    missing = []
    
    for module, package in dependencies.items():
        try:
            __import__(module.replace('dotenv', 'dotenv'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package.split(' ')[0])
    
    if missing:
        print(f"\n⚠️  Missing dependencies: {', '.join(missing)}")
        print(f"   Install with: pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies installed!")
    return True


def check_ffmpeg():
    """Check if FFmpeg is installed"""
    print("\n🔍 Checking FFmpeg...\n")
    
    import subprocess
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg installed: {version_line}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    print("❌ FFmpeg not found")
    print("   Install FFmpeg:")
    print("   - Windows: choco install ffmpeg")
    print("   - macOS: brew install ffmpeg")
    print("   - Linux: sudo apt-get install ffmpeg")
    return False


def check_api_key():
    """Check if API key is configured"""
    print("\n🔍 Checking API key...\n")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('ASSEMBLYAI_API_KEY')
    
    if api_key:
        masked_key = api_key[:8] + '*' * (len(api_key) - 12) + api_key[-4:]
        print(f"✅ API key found: {masked_key}")
        return True
    else:
        print("❌ API key not found")
        print("   Set ASSEMBLYAI_API_KEY in .env file or environment")
        return False


def test_import():
    """Test if sync_lyrics.py can be imported"""
    print("\n🔍 Testing sync_lyrics.py import...\n")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        import sync_lyrics
        print("✅ sync_lyrics.py imports successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Sync Lyrics - Installation Test")
    print("=" * 60 + "\n")
    
    results = []
    
    results.append(("Dependencies", check_dependencies()))
    results.append(("FFmpeg", check_ffmpeg()))
    results.append(("API Key", check_api_key()))
    results.append(("Import", test_import()))
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60 + "\n")
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 All tests passed! You're ready to use sync_lyrics.py")
        print("\nTry it with:")
        print("  python sync_lyrics.py your_audio_file.mp3 --color")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
    
    print()
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
