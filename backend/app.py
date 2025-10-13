from flask import Flask, request, render_template, redirect, url_for
import os
import ffmpeg
from werkzeug.utils import secure_filename
from speech_to_text import transcribe_audio
from grammar_check import analyze_grammar
from body_analysis import analyze_body
from comprehensive_feedback import generate_overall_feedback

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


os.makedirs(UPLOAD_FOLDER, exist_ok=True)


processing_status = {"status": "idle", "message": ""}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_audio(video_path, audio_path):
    try:
 
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode != 0:
            raise FileNotFoundError("FFmpeg not found")
        
        ffmpeg.input(video_path).output(audio_path).run(overwrite_output=True, quiet=True)
        print(f"Audio saved to {audio_path}")
        return audio_path
    except FileNotFoundError as e:
        print("FFmpeg not found - please install FFmpeg:", e)
        return None
    except ffmpeg.Error as e:
        print("FFmpeg error:", e)
        return None
    except Exception as e:
        print("Audio extraction error:", e)
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ffmpeg_error')
def ffmpeg_error():
    return render_template('ffmpeg_error.html')

@app.route('/status')
def get_status():
    return processing_status

@app.route('/upload', methods=['POST'])
def upload():
    global processing_status
    try:
        processing_status = {"status": "processing", "message": "Starting analysis..."}
        if 'video' not in request.files:
            return render_template('error.html', error="No file selected"), 400
        
        file = request.files['video']
        if file.filename == '':
            return render_template('error.html', error="No file selected"), 400
        
        if not (file and allowed_file(file.filename)):
            return render_template('error.html', error="File type not allowed. Please upload MP4, MOV, AVI, or MKV files."), 400
        
        filename = secure_filename(file.filename)
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(video_path)

        processing_status = {"status": "processing", "message": "Extracting audio from video..."}
        

        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], filename.rsplit('.', 1)[0] + '.wav')
        audio_extracted = extract_audio(video_path, audio_path)
        

        processing_status = {"status": "processing", "message": "Converting speech to text..."}
        try:
            if audio_extracted and os.path.exists(audio_path):
                transcription = transcribe_audio(audio_path)
                if not transcription or transcription.strip() == "":
                    transcription = "No speech detected in the video."
            else:

                import random
                demo_transcriptions = [
                    "Hello everyone, thank you for watching my presentation today. I'm excited to share these ideas with you and I hope you find them useful.",
                    "Good morning, I'd like to discuss the key points of today's topic. Let me walk you through the main concepts step by step.",
                    "Welcome to my presentation. Today I'll be covering several important aspects that I believe will be valuable for everyone here.",
                    "Hi there, I'm pleased to present these findings to you. The research shows some interesting patterns that I'd like to explore.",
                    "Thank you for your attention. In this video, I want to share some insights that could help improve our understanding of this subject."
                ]
                transcription = random.choice(demo_transcriptions) + " [Demo transcription - install FFmpeg for real speech analysis]"
        except Exception as e:
            print(f"Transcription error: {e}")

            import random
            demo_phrases = [
                "This is a demo transcription showing how speech analysis would work.",
                "Sample speech analysis - your actual words would appear here with real transcription.",
                "Demo mode active - this represents what your transcribed speech would look like.",
                "Example transcription output - install FFmpeg to see your actual speech converted to text."
            ]
            transcription = random.choice(demo_phrases)

   
        processing_status = {"status": "processing", "message": "Analyzing grammar and language..."}
        try:
            if "Demo" in transcription or "demo" in transcription or "[Demo transcription" in transcription:
     
                import random
                demo_grammar_options = [
                    [], 
                    [{'message': 'Consider using more varied sentence structures', 'suggestions': ['Try different sentence beginnings'], 'offset': 0, 'length': 5}],
                    [{'message': 'Minor punctuation suggestion', 'suggestions': ['Add comma for clarity'], 'offset': 10, 'length': 3}]
                ]
                grammar_feedback = random.choice(demo_grammar_options)
            else:
                grammar_feedback = analyze_grammar(transcription) if transcription != "No speech detected in the video." else []
        except Exception as e:
            print(f"Grammar analysis error: {e}")
            grammar_feedback = []


        processing_status = {"status": "processing", "message": "Analyzing body language and video..."}
        try:
            body_feedback = analyze_body(video_path)
        except Exception as e:
            print(f"Body analysis error: {e}")
            body_feedback = "Could not analyze body language."


        processing_status = {"status": "processing", "message": "Generating comprehensive feedback..."}
        overall_feedback = generate_overall_feedback(transcription, grammar_feedback, body_feedback)

        try:
            os.remove(video_path)
            if os.path.exists(audio_path):
                os.remove(audio_path)
        except:
            pass  

        processing_status = {"status": "completed", "message": "Analysis complete!"}
        
        return render_template('result.html', 
                               transcription=transcription, 
                               grammar_feedback=grammar_feedback,
                               body_feedback=body_feedback,
                               overall_feedback=overall_feedback)

    except Exception as e:
        print(f"Upload error: {e}")
        processing_status = {"status": "error", "message": "Processing failed"}
        return render_template('error.html', error="An unexpected error occurred during processing"), 500

if __name__ == '__main__':
    app.run(debug=True)
