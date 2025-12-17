#!/usr/bin/env python3
"""
Test the enhanced speech recognition and grammar checking
"""

import os
import sys

# Add backend to path
sys.path.append(os.path.dirname(__file__))

def test_speech_recognition():
    """Test speech recognition capabilities"""
    print("🧪 Testing Enhanced Speech Recognition")
    print("=" * 50)
    
    try:
        from speech_recognition_enhanced import transcribe_audio_comprehensive, test_transcription_methods
        
        print("✅ Enhanced speech recognition module loaded")
        
        # Test available methods
        test_transcription_methods()
        
        # Test with a dummy file to check functionality
        print("\n🎤 Testing transcription function...")
        result = transcribe_audio_comprehensive("dummy.wav")
        print(f"Result: {result[:100]}...")
        
    except Exception as e:
        print(f"❌ Speech recognition test failed: {e}")

def test_grammar_checking():
    """Test grammar checking capabilities"""
    print("\n🧪 Testing Enhanced Grammar Checking")
    print("=" * 50)
    
    try:
        from grammar_check import analyze_grammar
        
        print("✅ Grammar checking module loaded")
        
        # Test with sample text containing errors
        test_texts = [
            "hello this is Pranav Pawar",  # Your actual transcription
            "This are a test sentence with grammar error.",  # Intentional error
            "I are going to the store and you was there yesterday.",  # Multiple errors
            "The presentation presentation was very good and informative.",  # Repeated word
            "This is presentation about artificial intelligence and machine learning algorithms."  # Missing article
        ]
        
        for i, text in enumerate(test_texts, 1):
            print(f"\n📝 Test {i}: '{text}'")
            issues = analyze_grammar(text)
            
            if issues:
                print(f"   Found {len(issues)} grammar issues:")
                for issue in issues:
                    print(f"   - {issue['message']}")
                    if issue['suggestions']:
                        print(f"     Suggestions: {', '.join(issue['suggestions'][:2])}")
            else:
                print("   ✅ No grammar issues detected")
        
    except Exception as e:
        print(f"❌ Grammar checking test failed: {e}")

def test_libraries():
    """Test if required libraries are available"""
    print("\n🧪 Testing Required Libraries")
    print("=" * 50)
    
    libraries = [
        ("speech_recognition", "SpeechRecognition"),
        ("pydub", "Pydub"),
        ("language_tool_python", "LanguageTool"),
        ("cv2", "OpenCV"),
        ("numpy", "NumPy")
    ]
    
    for module_name, display_name in libraries:
        try:
            __import__(module_name)
            print(f"✅ {display_name}: Available")
        except ImportError:
            print(f"❌ {display_name}: Not available")

if __name__ == "__main__":
    print("🚀 Enhanced AI Speech Analysis - Testing Suite")
    print("=" * 60)
    
    test_libraries()
    test_speech_recognition()
    test_grammar_checking()
    
    print("\n" + "=" * 60)
    print("🎯 Testing complete! Upload your 7-minute video to see enhanced analysis.")
    print("📱 Go to: http://127.0.0.1:5000")