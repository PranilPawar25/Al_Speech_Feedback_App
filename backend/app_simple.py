from flask import Flask, request, render_template, redirect, url_for, jsonify
from flask_socketio import SocketIO, emit
import os
import time
from werkzeug.utils import secure_filename
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAX_CONTENT_LENGTH'] = None  # No file size limit
socketio = SocketIO(app, cors_allowed_origins="*")
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

processing_status = {"status": "idle", "message": "", "progress": 0}

def update_progress(status, message, progress):
    """Update processing status and emit to connected clients"""
    global processing_status
    processing_status = {"status": status, "message": message, "progress": progress}
    socketio.emit('progress_update', processing_status)
    print(f"Progress: {progress}% - {message}")
    time.sleep(0.5)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def demo_transcribe_audio():
    """Demo transcription function"""
    demo_transcriptions = [
        "Hello everyone, thank you for watching my presentation today. I'm excited to share these ideas with you and I hope you find them useful.",
        "Good morning, I'd like to discuss the key points of today's topic. Let me walk you through the main concepts step by step.",
        "Welcome to my presentation. Today I'll be covering several important aspects that I believe will be valuable for everyone here.",
        "Hi there, I'm pleased to present these findings to you. The research shows some interesting patterns that I'd like to explore.",
        "Thank you for your attention. In this video, I want to share some insights that could help improve our understanding of this subject."
    ]
    return random.choice(demo_transcriptions)

def demo_grammar_check(text):
    """Demo grammar analysis"""
    demo_options = [
        [],
        [{'message': 'Consider using more varied sentence structures', 'suggestions': ['Try different sentence beginnings'], 'offset': 0, 'length': 5}],
        [{'message': 'Minor punctuation suggestion', 'suggestions': ['Add comma for clarity'], 'offset': 10, 'length': 3}]
    ]
    return random.choice(demo_options)

def demo_body_analysis():
    """Demo body language analysis"""
    return "Good posture and eye contact detected. Consider using more hand gestures to emphasize key points."

def demo_overall_feedback(transcription, grammar_feedback, body_feedback, analysis_mode):
    """Demo comprehensive feedback"""
    overall_score = random.randint(70, 88)
    return {
        'speech_score': random.randint(70, 90),
        'grammar_score': random.randint(75, 95),
        'body_score': random.randint(65, 85),
        'overall_score': overall_score,
        'score': f'{overall_score}/100',
        'overall_assessment': 'Great presentation! Your speech was clear and well-structured.',
        'summary': 'Great presentation! Your speech was clear and well-structured.',
        'improvements': ['Consider varying your pace', 'Use more hand gestures', 'Make more eye contact'],
        'strengths': ['Clear articulation', 'Good content structure', 'Confident delivery'],
        'detailed_feedback': [
            'Your speech clarity was excellent with clear articulation throughout the presentation.',
            'Grammar analysis shows strong command of language with minimal issues detected.',
            'Body language demonstrates good presence with room for enhanced gestures.',
            'Overall delivery shows confidence and professional presentation skills.'
        ]
    }

def demo_format_body_feedback(body_feedback, body_score):
    """Demo formatted body feedback"""
    if not body_feedback:
        return {
            'summary': 'Vocal-only analysis completed - body language assessment not available in this mode.',
            'sections': [],
            'score': body_score,
            'recommendations': [
                'Practice vocal variety and tone modulation',
                'Work on speech pacing and clarity',
                'Consider adding pauses for emphasis'
            ],
            'technical_details': {
                'method': 'Vocal Analysis',
                'confidence': 85.0,
                'detection_rate': 95,
                'keypoints': 'N/A',
                'precision': 'Audio-based'
            }
        }
    
    return {
        'summary': 'Good body language foundation with natural movements and professional presence.',
        'sections': [
            {
                'title': 'Head/Face Analysis',
                'icon': '😊',
                'content': 'Good head positioning with natural facial expressions. Consider more frequent nods to show engagement.'
            },
            {
                'title': 'Arms/Gestures',
                'icon': '👋',
                'content': 'Moderate use of hand gestures. Try incorporating more expressive movements to emphasize key points.'
            },
            {
                'title': 'Posture/Stance',
                'icon': '🧍',
                'content': 'Stable and professional posture maintained throughout. Good foundation for confident presentation.'
            },
            {
                'title': 'Overall Coordination',
                'icon': '🎭',
                'content': 'Natural coordination between different body regions. Room for more dynamic movement patterns.'
            }
        ],
        'score': body_score,
        'recommendations': [
            'Practice more frequent head nods to show engagement',
            'Develop more expressive hand gestures',
            'Use purposeful weight shifts and stance changes',
            'Enhance facial expressiveness and animation'
        ],
        'technical_details': {
            'method': 'YOLO v8 Pose Detection',
            'confidence': 87.5,
            'detection_rate': 92,
            'keypoints': 17,
            'precision': 'Pixel-level'
        }
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/status')
def get_status():
    return processing_status

@app.route('/upload', methods=['POST'])
def upload():
    global processing_status
    try:
        update_progress("processing", "🚀 Starting AI analysis...", 5)
        
        if 'video' not in request.files:
            return render_template('error.html', error="No file selected"), 400
        
        file = request.files['video']
        if file.filename == '':
            return render_template('error.html', error="No file selected"), 400
        
        if not (file and allowed_file(file.filename)):
            return render_template('error.html', error="File type not allowed. Please upload MP4, MOV, AVI, or MKV files."), 400
        
        analysis_mode = request.form.get('analysis_mode', 'full')
        
        update_progress("processing", "📁 Saving uploaded video...", 10)
        filename = secure_filename(file.filename)
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(video_path)

        update_progress("processing", "🎵 Extracting audio from video...", 20)
        update_progress("processing", "🎤 Converting speech to text...", 35)
        
        # Demo transcription
        transcription = demo_transcribe_audio() + " [Demo Mode - Install FFmpeg and dependencies for real analysis]"
        
        update_progress("processing", "✍️ Analyzing grammar and language...", 50)
        grammar_feedback = demo_grammar_check(transcription)
        
        if analysis_mode == 'full':
            update_progress("processing", "🎭 Analyzing body language and video...", 70)
            body_feedback = demo_body_analysis()
        else:
            update_progress("processing", "🎵 Analyzing vocal tone and delivery...", 70)
            body_feedback = None
        
        update_progress("processing", "📊 Generating comprehensive feedback...", 85)
        overall_feedback = demo_overall_feedback(transcription, grammar_feedback, body_feedback, analysis_mode)
        
        # Clean up uploaded file
        try:
            os.remove(video_path)
        except:
            pass
        
        update_progress("completed", "✅ Analysis complete!", 100)
        
        # Format body feedback
        body_score_value = overall_feedback.get('body_score', 70)
        formatted_body_feedback = demo_format_body_feedback(body_feedback, body_score_value)
        
        return render_template('result.html', 
                               transcription=transcription, 
                               grammar_feedback=grammar_feedback,
                               body_feedback=body_feedback,
                               formatted_body_feedback=formatted_body_feedback,
                               overall_feedback=overall_feedback,
                               speech_score=overall_feedback.get('speech_score', 75),
                               grammar_score=overall_feedback.get('grammar_score', 80),
                               body_score=body_score_value,
                               analysis_mode=analysis_mode)

    except Exception as e:
        print(f"Upload error: {e}")
        update_progress("error", "❌ Processing failed", 0)
        return render_template('error.html', error="An unexpected error occurred during processing"), 500

@app.route('/progress')
def get_progress():
    return jsonify(processing_status)

if __name__ == '__main__':
    print("🚀 Starting AI Speech Feedback App...")
    print("📱 Open your browser and go to: http://127.0.0.1:5000")
    print("🎯 Demo mode active - upload any video to see how it works!")
    socketio.run(app, debug=True, host='127.0.0.1', port=5000)