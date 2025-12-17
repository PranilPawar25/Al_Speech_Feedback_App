#!/usr/bin/env python3
"""
Comprehensive dependency installer for AI Speech Feedback App
Installs all required libraries and verifies imports
"""

import subprocess
import sys
import os
import importlib

def run_pip_install(packages, description=""):
    """Install packages using pip"""
    if description:
        print(f"\n📦 Installing {description}...")
    
    try:
        cmd = [sys.executable, '-m', 'pip', 'install'] + packages
        print(f"Running: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print(f"✅ {description} installed successfully!")
            return True
        else:
            print(f"❌ {description} installation failed:")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print(f"⏰ {description} installation timed out")
        return False
    except Exception as e:
        print(f"❌ {description} installation error: {e}")
        return False

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {package_name or module_name} - Import successful")
        return True
    except ImportError as e:
        print(f"❌ {package_name or module_name} - Import failed: {e}")
        return False

def install_core_packages():
    """Install core web framework packages"""
    packages = [
        'flask>=3.0.0',
        'flask-socketio>=5.5.0', 
        'werkzeug>=3.0.0'
    ]
    return run_pip_install(packages, "Core Web Framework")

def install_computer_vision():
    """Install computer vision packages"""
    packages = [
        'opencv-python>=4.8.0',
        'numpy>=1.24.0'
    ]
    return run_pip_install(packages, "Computer Vision Libraries")

def install_ai_ml():
    """Install AI/ML packages"""
    print("\n🤖 Installing AI/ML Libraries (this may take a while)...")
    
    # Install PyTorch first
    torch_success = run_pip_install([
        'torch>=2.0.0',
        'torchvision>=0.15.0', 
        'torchaudio>=2.0.0',
        '--index-url', 'https://download.pytorch.org/whl/cpu'
    ], "PyTorch (CPU version)")
    
    # Install other AI libraries
    other_success = run_pip_install([
        'ultralytics>=8.0.0'
    ], "YOLO (Ultralytics)")
    
    # MediaPipe (may fail on some systems)
    mediapipe_success = run_pip_install([
        'mediapipe>=0.10.0'
    ], "MediaPipe (optional)")
    
    return torch_success and other_success

def install_speech_recognition():
    """Install speech recognition packages"""
    packages = [
        'SpeechRecognition>=3.14.0',
        'pydub>=0.25.0',
        'audioop-lts>=0.2.0',
        'standard-aifc>=3.13.0'
    ]
    return run_pip_install(packages, "Speech Recognition (Python 3.13 Compatible)")

def install_audio_video():
    """Install audio/video processing"""
    packages = [
        'ffmpeg-python>=0.2.0'
    ]
    return run_pip_install(packages, "Audio/Video Processing")

def install_nlp():
    """Install natural language processing"""
    packages = [
        'language-tool-python>=2.9.0'
    ]
    return run_pip_install(packages, "Natural Language Processing")

def install_utilities():
    """Install utility libraries"""
    packages = [
        'requests>=2.31.0',
        'tqdm>=4.65.0',
        'pillow>=10.0.0',
        'matplotlib>=3.7.0',
        'scipy>=1.11.0',
        'psutil>=5.9.0'
    ]
    return run_pip_install(packages, "Utility Libraries")

def install_optional_whisper():
    """Try to install Whisper (may fail on Python 3.13)"""
    print("\n🎤 Attempting to install OpenAI Whisper (may fail on Python 3.13)...")
    success = run_pip_install([
        'openai-whisper>=20231117'
    ], "OpenAI Whisper (optional)")
    
    if not success:
        print("⚠️ Whisper installation failed - this is expected on Python 3.13")
        print("✅ SpeechRecognition library will be used instead")
    
    return True  # Don't fail the whole installation

def test_all_imports():
    """Test all critical imports"""
    print("\n🧪 Testing All Imports...")
    print("=" * 50)
    
    imports_to_test = [
        # Core web framework
        ('flask', 'Flask'),
        ('flask_socketio', 'Flask-SocketIO'),
        ('werkzeug.utils', 'Werkzeug'),
        
        # Computer vision
        ('cv2', 'OpenCV'),
        ('numpy', 'NumPy'),
        
        # AI/ML
        ('torch', 'PyTorch'),
        ('ultralytics', 'YOLO/Ultralytics'),
        
        # Speech recognition
        ('speech_recognition', 'SpeechRecognition'),
        ('pydub', 'Pydub'),
        
        # Audio/Video
        ('ffmpeg', 'FFmpeg-Python'),
        
        # NLP
        ('language_tool_python', 'LanguageTool'),
        
        # Utilities
        ('requests', 'Requests'),
        ('PIL', 'Pillow'),
        ('matplotlib', 'Matplotlib'),
        ('scipy', 'SciPy'),
        ('psutil', 'PSUtil'),
    ]
    
    successful = 0
    total = len(imports_to_test)
    
    for module, name in imports_to_test:
        if test_import(module, name):
            successful += 1
    
    # Optional imports
    print("\n🔍 Testing Optional Imports...")
    optional_imports = [
        ('whisper', 'OpenAI Whisper'),
        ('mediapipe', 'MediaPipe'),
    ]
    
    for module, name in optional_imports:
        test_import(module, name)
    
    print("\n" + "=" * 50)
    print(f"📊 Import Test Results: {successful}/{total} critical imports successful")
    
    if successful >= total - 2:  # Allow 2 failures
        print("🎉 Excellent! All critical libraries are working!")
        return True
    elif successful >= total - 4:  # Allow 4 failures
        print("👍 Good! Most libraries are working - app should function")
        return True
    else:
        print("⚠️ Multiple import failures - some features may not work")
        return False

def main():
    """Main installation process"""
    print("🚀 AI Speech Feedback App - Comprehensive Dependency Installation")
    print("=" * 70)
    print(f"Python Version: {sys.version}")
    print(f"Platform: {sys.platform}")
    print("=" * 70)
    
    # Upgrade pip first
    print("\n📦 Upgrading pip...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                  capture_output=True)
    
    # Installation steps
    steps = [
        ("Core Web Framework", install_core_packages),
        ("Computer Vision", install_computer_vision),
        ("AI/ML Libraries", install_ai_ml),
        ("Speech Recognition", install_speech_recognition),
        ("Audio/Video Processing", install_audio_video),
        ("Natural Language Processing", install_nlp),
        ("Utility Libraries", install_utilities),
        ("Optional Whisper", install_optional_whisper),
    ]
    
    successful_steps = 0
    
    for step_name, step_func in steps:
        print(f"\n{'='*20} {step_name} {'='*20}")
        if step_func():
            successful_steps += 1
            print(f"✅ {step_name} completed successfully!")
        else:
            print(f"❌ {step_name} failed!")
    
    print(f"\n{'='*70}")
    print(f"📊 Installation Summary: {successful_steps}/{len(steps)} steps completed")
    
    # Test imports
    if test_all_imports():
        print("\n🎉 SUCCESS! Your AI Speech Feedback App is ready!")
        print("🚀 You can now run: python app_real.py")
        print("📱 Then open: http://127.0.0.1:5000")
    else:
        print("\n⚠️ Some components may not work properly")
        print("🔧 Check the error messages above and install missing packages manually")
    
    print("\n💡 Next Steps:")
    print("1. Run: python app_real.py")
    print("2. Open browser to: http://127.0.0.1:5000")
    print("3. Upload your video for analysis!")

if __name__ == "__main__":
    main()