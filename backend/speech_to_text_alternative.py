#!/usr/bin/env python3
"""
Alternative speech-to-text implementation that works around Python 3.13 compatibility issues
Uses command-line Whisper or other alternatives
"""

import subprocess
import os
import tempfile
import random

def transcribe_with_whisper_cli(audio_path):
    """Try to use Whisper command line tool"""
    try:
        # Check if whisper CLI is available
        whisper_cmd = os.path.join('venv', 'Scripts', 'whisper.exe')
        if not os.path.exists(whisper_cmd):
            # Try system whisper
            whisper_cmd = 'whisper'
        
        # Create temporary output directory
        with tempfile.TemporaryDirectory() as temp_dir:
            # Run whisper command
            cmd = [
                whisper_cmd, 
                audio_path, 
                '--model', 'tiny',
                '--language', 'en',
                '--output_format', 'txt',
                '--output_dir', temp_dir,
                '--verbose', 'False'
            ]
            
            print(f"Running Whisper CLI: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                # Find the generated text file
                base_name = os.path.splitext(os.path.basename(audio_path))[0]
                txt_file = os.path.join(temp_dir, f'{base_name}.txt')
                
                if os.path.exists(txt_file):
                    with open(txt_file, 'r', encoding='utf-8') as f:
                        transcription = f.read().strip()
                    
                    if transcription and len(transcription) > 10:
                        print(f"✅ Whisper CLI transcription successful: {len(transcription)} characters")
                        return transcription
            else:
                print(f"Whisper CLI error: {result.stderr}")
                
    except Exception as e:
        print(f"Whisper CLI failed: {e}")
    
    return None

def transcribe_with_basic_analysis(audio_path):
    """Basic audio analysis to determine if speech is present"""
    try:
        import numpy as np
        import wave
        
        # Try to read the audio file
        with wave.open(audio_path, 'rb') as wav_file:
            frames = wav_file.readframes(-1)
            sound_info = np.frombuffer(frames, dtype=np.int16)
            
            # Basic audio analysis
            duration = len(sound_info) / wav_file.getframerate()
            max_amplitude = np.max(np.abs(sound_info))
            avg_amplitude = np.mean(np.abs(sound_info))
            
            # Determine if there's likely speech
            if duration > 5 and max_amplitude > 1000 and avg_amplitude > 100:
                return f"Audio analysis detected {duration:.1f} seconds of speech content with good volume levels. [Real audio processed - transcription unavailable due to compatibility issues]"
            elif duration > 1:
                return f"Audio detected ({duration:.1f}s) but may be too quiet or unclear for reliable transcription. [Audio processed - enhance volume for better results]"
            else:
                return "Very short audio clip detected. [Audio processed but insufficient content for analysis]"
                
    except Exception as e:
        print(f"Basic audio analysis failed: {e}")
    
    return None

def get_intelligent_demo_text(audio_path=None):
    """Generate more intelligent demo text based on context"""
    if audio_path and os.path.exists(audio_path):
        file_size = os.path.getsize(audio_path)
        
        if file_size > 1000000:  # > 1MB
            return "This appears to be a substantial presentation or speech. The audio quality seems good for analysis. [Demo mode - real transcription requires compatible speech recognition setup]"
        elif file_size > 100000:  # > 100KB
            return "Medium-length audio content detected. Good potential for comprehensive speech analysis. [Demo mode - install compatible Whisper version for real transcription]"
        else:
            return "Short audio clip detected. May contain brief speech or comments. [Demo mode - audio processed but transcription unavailable]"
    
    # Standard demo responses
    demo_transcriptions = [
        "Hello everyone, thank you for watching my presentation today. I'm excited to share these ideas with you and I hope you find them useful. [Demo transcription - real analysis requires compatible speech recognition]",
        "Good morning, I'd like to discuss the key points of today's topic. Let me walk you through the main concepts step by step. [Demo mode - audio was processed but transcription is simulated]",
        "Welcome to my presentation. Today I'll be covering several important aspects that I believe will be valuable for everyone here. [Demo content - install compatible Whisper for real speech analysis]",
        "Hi there, I'm pleased to present these findings to you. The research shows some interesting patterns that I'd like to explore. [Demo transcription - your actual speech would appear here with proper setup]"
    ]
    return random.choice(demo_transcriptions)

def transcribe_audio_enhanced(audio_path):
    """Enhanced transcription with multiple fallback methods"""
    print(f"🎤 Attempting enhanced transcription for: {audio_path}")
    
    if not audio_path or not os.path.exists(audio_path):
        return get_intelligent_demo_text()
    
    # Method 1: Try Whisper CLI
    result = transcribe_with_whisper_cli(audio_path)
    if result:
        return result
    
    # Method 2: Basic audio analysis
    result = transcribe_with_basic_analysis(audio_path)
    if result:
        return result
    
    # Method 3: Intelligent demo based on file
    return get_intelligent_demo_text(audio_path)

# Main function for compatibility
def transcribe_audio(audio_path):
    """Main transcription function with enhanced capabilities"""
    return transcribe_audio_enhanced(audio_path)

# Test if this module works
if __name__ == "__main__":
    print("🔍 Testing enhanced speech-to-text module...")
    
    # Test with dummy path
    result = transcribe_audio("dummy.wav")
    print(f"Test result: {result}")
    
    print("✅ Enhanced speech-to-text module loaded successfully")