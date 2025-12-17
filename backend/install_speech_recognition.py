#!/usr/bin/env python3
"""
Install alternative speech recognition that works with Python 3.13
"""

import subprocess
import sys
import os

def install_speech_recognition():
    """Install SpeechRecognition library that works with Python 3.13"""
    try:
        print("📦 Installing SpeechRecognition library...")
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', 
            'SpeechRecognition', 'pyaudio', 'pydub'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ SpeechRecognition installed successfully!")
            return True
        else:
            print(f"❌ Installation failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Installation error: {e}")
        return False

def test_speech_recognition():
    """Test if speech recognition is working"""
    try:
        import speech_recognition as sr
        print("✅ SpeechRecognition imported successfully")
        
        # Test recognizer
        r = sr.Recognizer()
        print("✅ Recognizer created successfully")
        
        return True
    except Exception as e:
        print(f"❌ SpeechRecognition test failed: {e}")
        return False

def main():
    print("🎤 Installing Speech Recognition for Python 3.13")
    print("=" * 50)
    
    if install_speech_recognition():
        if test_speech_recognition():
            print("\n🎉 SUCCESS! Speech recognition is ready!")
            print("✅ Compatible with Python 3.13")
            print("🔄 Restart your app to use real speech transcription")
        else:
            print("\n⚠️ Installation succeeded but testing failed")
    else:
        print("\n❌ Installation failed")
        print("💡 Try manual installation: pip install SpeechRecognition")

if __name__ == "__main__":
    main()