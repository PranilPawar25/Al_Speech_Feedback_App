#!/usr/bin/env python3
"""
FFmpeg installer and configuration helper for Windows
"""

import subprocess
import sys
import os
import urllib.request
import zipfile
import shutil

def check_winget():
    """Check if winget is available"""
    try:
        result = subprocess.run(['winget', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

def install_ffmpeg_winget():
    """Install FFmpeg using winget"""
    try:
        print("📦 Installing FFmpeg using winget...")
        result = subprocess.run(['winget', 'install', 'Gyan.FFmpeg.Essentials'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg installed successfully via winget!")
            return True
        else:
            print(f"❌ Winget installation failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Winget installation error: {e}")
        return False

def download_ffmpeg_manual():
    """Download and extract FFmpeg manually"""
    try:
        print("📥 Downloading FFmpeg manually...")
        
        # Create ffmpeg directory
        ffmpeg_dir = "C:\\ffmpeg"
        if not os.path.exists(ffmpeg_dir):
            os.makedirs(ffmpeg_dir)
        
        # Download FFmpeg (using a stable release)
        url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        zip_path = os.path.join(ffmpeg_dir, "ffmpeg.zip")
        
        print("⬇️ Downloading FFmpeg (this may take a few minutes)...")
        urllib.request.urlretrieve(url, zip_path)
        
        print("📂 Extracting FFmpeg...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(ffmpeg_dir)
        
        # Find the extracted folder and move contents
        for item in os.listdir(ffmpeg_dir):
            item_path = os.path.join(ffmpeg_dir, item)
            if os.path.isdir(item_path) and item.startswith('ffmpeg-'):
                # Move bin folder contents to main ffmpeg directory
                bin_src = os.path.join(item_path, 'bin')
                bin_dst = os.path.join(ffmpeg_dir, 'bin')
                if os.path.exists(bin_src):
                    if not os.path.exists(bin_dst):
                        shutil.move(bin_src, bin_dst)
                    else:
                        # Copy files if destination exists
                        for file in os.listdir(bin_src):
                            shutil.copy2(os.path.join(bin_src, file), 
                                       os.path.join(bin_dst, file))
                break
        
        # Clean up
        os.remove(zip_path)
        
        # Test installation
        ffmpeg_exe = os.path.join(ffmpeg_dir, 'bin', 'ffmpeg.exe')
        if os.path.exists(ffmpeg_exe):
            result = subprocess.run([ffmpeg_exe, '-version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"✅ FFmpeg installed successfully at: {ffmpeg_exe}")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Manual installation error: {e}")
        return False

def add_to_path(directory):
    """Add directory to system PATH (requires admin rights)"""
    try:
        # This is a simplified version - in practice, you'd need admin rights
        print(f"💡 To use FFmpeg from anywhere, add this to your PATH:")
        print(f"   {directory}")
        print("   You can do this in System Properties > Environment Variables")
        return True
    except Exception as e:
        print(f"❌ PATH modification error: {e}")
        return False

def main():
    print("🎬 FFmpeg Installation Helper")
    print("=" * 40)
    
    # Check if FFmpeg is already installed
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFmpeg is already installed and available in PATH!")
            return
    except:
        pass
    
    print("❌ FFmpeg not found in PATH. Installing...")
    
    # Try winget first
    if check_winget():
        print("🔍 Winget detected. Attempting installation...")
        if install_ffmpeg_winget():
            return
        else:
            print("⚠️ Winget installation failed. Trying manual installation...")
    else:
        print("⚠️ Winget not available. Using manual installation...")
    
    # Try manual installation
    if download_ffmpeg_manual():
        print("\n🎉 FFmpeg installation completed!")
        print("\n📋 Next steps:")
        print("1. Restart your command prompt/terminal")
        print("2. Run: python check_dependencies.py")
        print("3. If FFmpeg is still not found, add C:\\ffmpeg\\bin to your PATH")
    else:
        print("\n❌ Automatic installation failed.")
        print("\n🔧 Manual installation steps:")
        print("1. Download FFmpeg from: https://ffmpeg.org/download.html")
        print("2. Extract to C:\\ffmpeg\\")
        print("3. Add C:\\ffmpeg\\bin to your system PATH")
        print("4. Restart your terminal and test with: ffmpeg -version")

if __name__ == "__main__":
    main()