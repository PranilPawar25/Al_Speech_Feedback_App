#!/usr/bin/env python3
"""
AI Speech Feedback App - Module Testing Script
This script demonstrates the output of all modules with sample data.
"""

import os
import json
from datetime import datetime

# Import our custom modules
from speech_to_text import transcribe_audio
from grammar_check import analyze_grammar
from body_analysis import analyze_body
from comprehensive_feedback import generate_overall_feedback

def print_separator(title):
    """Print a nice separator with title"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def print_subsection(title):
    """Print a subsection header"""
    print(f"\n--- {title} ---")

def test_speech_to_text():
    """Test speech-to-text module"""
    print_separator("SPEECH-TO-TEXT MODULE TEST")
    
    # Test with sample text (since we don't have audio file)
    sample_audio_path = "sample_audio.wav"  # This won't exist, will trigger demo mode
    
    print("Testing transcribe_audio function...")
    print(f"Input: {sample_audio_path}")
    
    transcription = transcribe_audio(sample_audio_path)
    
    print(f"Output: {transcription}")
    print(f"Word count: {len(transcription.split())}")
    
    return transcription

def test_grammar_check(text):
    """Test grammar checking module"""
    print_separator("GRAMMAR CHECK MODULE TEST")
    
    print("Testing analyze_grammar function...")
    print(f"Input text: {text[:100]}...")
    
    grammar_feedback = analyze_grammar(text)
    
    print(f"Grammar issues found: {len(grammar_feedback)}")
    
    if grammar_feedback:
        print("\nDetailed grammar feedback:")
        for i, issue in enumerate(grammar_feedback, 1):
            print(f"  {i}. {issue['message']}")
            if issue['suggestions']:
                print(f"     Suggestions: {', '.join(issue['suggestions'])}")
            print(f"     Position: {issue['offset']}-{issue['offset'] + issue['length']}")
    else:
        print("✅ No grammar issues detected!")
    
    return grammar_feedback

def test_body_analysis():
    """Test body language analysis module"""
    print_separator("BODY LANGUAGE ANALYSIS MODULE TEST")
    
    # Test with sample video path (will trigger demo mode if file doesn't exist)
    sample_video_path = "sample_video.mp4"
    
    print("Testing analyze_body function...")
    print(f"Input: {sample_video_path}")
    
    body_feedback = analyze_body(sample_video_path)
    
    print("Body language analysis result:")
    print(f"  {body_feedback}")
    
    return body_feedback

def test_comprehensive_feedback(transcription, grammar_feedback, body_feedback):
    """Test comprehensive feedback generation"""
    print_separator("COMPREHENSIVE FEEDBACK MODULE TEST")
    
    print("Testing generate_overall_feedback function...")
    print("Inputs:")
    print(f"  - Transcription length: {len(transcription.split())} words")
    print(f"  - Grammar issues: {len(grammar_feedback) if isinstance(grammar_feedback, list) else 'N/A'}")
    print(f"  - Body feedback length: {len(body_feedback)} characters")
    
    overall_feedback = generate_overall_feedback(transcription, grammar_feedback, body_feedback)
    
    print("\nComprehensive Feedback Results:")
    print(f"Overall Assessment: {overall_feedback['overall_assessment']}")
    print(f"Score: {overall_feedback['score']}")
    
    print("\nDetailed Feedback:")
    for feedback in overall_feedback['detailed_feedback']:
        print(f"  • {feedback}")
    
    return overall_feedback

def save_results_to_file(results):
    """Save all results to a JSON file"""
    print_separator("SAVING RESULTS")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"module_test_results_{timestamp}.json"
    
    # Convert results to JSON-serializable format
    json_results = {
        'timestamp': timestamp,
        'transcription': results['transcription'],
        'grammar_feedback': results['grammar_feedback'],
        'body_feedback': results['body_feedback'],
        'comprehensive_feedback': results['comprehensive_feedback']
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(json_results, f, indent=2, ensure_ascii=False)
    
    print(f"Results saved to: {filename}")
    return filename

def main():
    """Main function to run all tests"""
    print("🎤 AI SPEECH FEEDBACK APP - MODULE TESTING")
    print("=" * 60)
    print("This script tests all modules and shows their outputs")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Store results
    results = {}
    
    try:
        # Test 1: Speech-to-Text
        transcription = test_speech_to_text()
        results['transcription'] = transcription
        
        # Test 2: Grammar Check
        grammar_feedback = test_grammar_check(transcription)
        results['grammar_feedback'] = grammar_feedback
        
        # Test 3: Body Analysis
        body_feedback = test_body_analysis()
        results['body_feedback'] = body_feedback
        
        # Test 4: Comprehensive Feedback
        comprehensive_feedback = test_comprehensive_feedback(
            transcription, grammar_feedback, body_feedback
        )
        results['comprehensive_feedback'] = comprehensive_feedback
        
        # Save results
        results_file = save_results_to_file(results)
        
        # Final summary
        print_separator("TEST SUMMARY")
        print("✅ All modules tested successfully!")
        print(f"📊 Results saved to: {results_file}")
        print("\nModule Status:")
        print(f"  • Speech-to-Text: {'✅ Working' if transcription else '❌ Failed'}")
        print(f"  • Grammar Check: {'✅ Working' if isinstance(grammar_feedback, list) else '❌ Failed'}")
        print(f"  • Body Analysis: {'✅ Working' if body_feedback else '❌ Failed'}")
        print(f"  • Comprehensive: {'✅ Working' if comprehensive_feedback else '❌ Failed'}")
        
        print(f"\n🎯 Overall Score: {comprehensive_feedback.get('score', 'N/A')}")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()