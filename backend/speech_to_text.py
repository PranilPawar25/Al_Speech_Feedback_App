try:
    import whisper

    model = whisper.load_model("tiny")
    WHISPER_AVAILABLE = True
except ImportError:
    print("Whisper not available - running in demo mode")
    model = None
    WHISPER_AVAILABLE = False

def transcribe_audio(audio_path):
    if not WHISPER_AVAILABLE:
       
        import random
        demo_transcriptions = [
            "Hello everyone, thank you for watching my presentation today. I'm excited to share these ideas with you and I hope you find them useful.",
            "Good morning, I'd like to discuss the key points of today's topic. Let me walk you through the main concepts step by step.",
            "Welcome to my presentation. Today I'll be covering several important aspects that I believe will be valuable for everyone here.",
            "Hi there, I'm pleased to present these findings to you. The research shows some interesting patterns that I'd like to explore.",
            "Thank you for your attention. In this video, I want to share some insights that could help improve our understanding of this subject."
        ]
        return random.choice(demo_transcriptions) + " [Demo transcription - install dependencies for real speech analysis]"
    
    try:
        
        result = model.transcribe(audio_path, fp16=False, language='en')
        transcript = result["text"]
        return transcript.strip()
    except Exception as e:
        print(f"Transcription failed: {e}")
        return "Could not transcribe audio - using demo text for analysis."
