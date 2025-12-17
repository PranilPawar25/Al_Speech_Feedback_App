#!/usr/bin/env python3
"""
Dependency checker for AI Speech Feedback App
Checks if all required dependencies are properly installed and configured
"""

import subprocess
import sys
import os
import importlib

def check_python_package(package_name, import_name=None):
    """Check if a Python package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name} - OK")
        return True
    except ImportError:
        print(f"❌ {package_name} - NOT INSTALLED")
        return False

def check_ffmpeg():
    """Check if FFmpeg is available"""
    ffmpeg_paths = [
        "ffmpeg",  # If in PATH
        "C:\\Users\\{}\\AppData\\Local\\Microsoft\\WinGet\\Packages\\Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe\\ffmpeg-8.0.1-essentials_build\\bin\\ffmpeg.exe".format(os.environ.get('USERNAME', '')),
        "C:\\ffmpeg\\bin\\ffmpeg.exe",
        "C:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe"
    ]
    
    for path in ffmpeg_paths:
        try:
            result = subprocess.run([path, '-version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ FFmpeg found at: {path}")
                return True
        except:
            continue
    
    print("❌ FFmpeg - NOT FOUND")
    print("   Install FFmpeg from: https://ffmpeg.org/download.html")
    print("   Or use: winget install Gyan.FFmpeg.Essentials")
    return False

def check_yolo_model():
    """Check if YOLO model file exists"""
    model_path = "yolov8n-pose.pt"
    if os.path.exists(model_path):
        print(f"✅ YOLO model - OK ({model_path})")
        return True
    else:
        print(f"❌ YOLO model - NOT FOUND ({model_path})")
        print("   The model will be downloaded automatically on first use")
        return False

def main():
    print("🔍 Checking AI Speech Feedback App Dependencies...")
    print("=" * 50)
    
    all_good = True
    
    # Check Python packages
    packages = [
        ("Flask", "flask"),
        ("Flask-SocketIO", "flask_socketio"),
        ("OpenCV", "cv2"),
        ("NumPy", "numpy"),
        ("Whisper", "whisper"),
        ("Language Tool", "language_tool_python"),
        ("FFmpeg-Python", "ffmpeg"),
        ("MediaPipe", "mediapipe"),
        ("Ultralytics (YOLO)", "ultralytics"),
        ("PyTorch", "torch")
    ]
    
    print("\n📦 Python Packages:")
    for package_name, import_name in packages:
        if not check_python_package(package_name, import_name):
            all_good = False
    
    print("\n🛠️ External Tools:")
    if not check_ffmpeg():
        all_good = False
    
    print("\n🤖 AI Models:")
    check_yolo_model()  # Not critical, will download automatically
    
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 All critical dependencies are installed!")
        print("🚀 You can run the app with: python app.py")
    else:
        print("⚠️  Some dependencies are missing.")
        print("📋 Run setup_project.bat to install missing packages")
        print("🔧 Install FFmpeg manually for audio processing")
    
    print("\n💡 Tips:")
    print("   - For best results, ensure good lighting in videos")
    print("   - Use videos with clear audio for speech analysis")
    print("   - Make sure you're fully visible in the frame")

if __name__ == "__main__":
    main()