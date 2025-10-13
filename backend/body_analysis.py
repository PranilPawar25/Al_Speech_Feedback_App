try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    print("OpenCV not available - running in demo mode")
    CV2_AVAILABLE = False
    cv2 = None
    np = None
import os

def analyze_body(video_path):
    """
    Simplified body language analysis using OpenCV
    Analyzes video properties and basic visual features
    """
    if not CV2_AVAILABLE:
        
        import random
        demo_feedback_options = [
            "✅ Good video quality detected. 👋 Natural movement and gestures observed. 💡 Lighting appears adequate for clear visibility. 📐 Maintain eye contact with camera for better engagement.",
            "📹 Video analysis complete. 🎭 Dynamic presentation style detected. ☀️ Good lighting setup. 🤲 Consider using more open gestures for increased engagement.",
            "🎥 High quality video for analysis. 🧍 Moderate movement detected - consider more expressive gestures. ✅ Good lighting and visibility. 👁️ Make eye contact with the camera lens, not the screen.",
            "📺 Good video resolution. 📊 Varied movement patterns throughout video. 💡 Adequate lighting detected. 🎯 Maintain energy through varied gestures and posture changes."
        ]
        return random.choice(demo_feedback_options) + " [Demo analysis - install OpenCV for real video analysis]"
    
    try:
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return "Could not analyze video - file may be corrupted."
        
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        feedback = []
        
        
        if duration < 5:
            feedback.append("⏱️ Very short video - consider recording longer for better analysis.")
        elif duration > 60:
            feedback.append("📹 Long video detected - great for comprehensive analysis!")
        else:
            feedback.append("✅ Good video length for analysis.")
        
        
        if width < 640 or height < 480:
            feedback.append("📱 Low resolution video - higher quality would improve analysis.")
        elif width >= 1280 and height >= 720:
            feedback.append("🎥 High quality video - excellent for detailed analysis!")
        else:
            feedback.append("📺 Good video quality for analysis.")
        
        
        frame_samples = min(10, frame_count // 10)  
        brightness_values = []
        motion_values = []
        prev_frame = None
        
        for i in range(frame_samples):
           
            frame_pos = int((i / frame_samples) * frame_count)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
            
            ret, frame = cap.read()
            if not ret:
                continue
                
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            
            brightness = np.mean(gray)
            brightness_values.append(brightness)
            
            
            if prev_frame is not None:
                
                diff = cv2.absdiff(gray, prev_frame)
                motion = np.mean(diff)
                motion_values.append(motion)
            
            prev_frame = gray.copy()
        
        cap.release()
        

        if brightness_values:
            avg_brightness = np.mean(brightness_values)
            if avg_brightness < 80:
                feedback.append("💡 Video appears dark - better lighting would improve your visibility.")
            elif avg_brightness > 200:
                feedback.append("☀️ Video appears overexposed - consider adjusting lighting.")
            else:
                feedback.append("✅ Good lighting detected - you're clearly visible.")
        

        if motion_values:
            avg_motion = np.mean(motion_values)
            motion_variance = np.var(motion_values) if len(motion_values) > 1 else 0
            
            if avg_motion < 3:
                feedback.append("🧍 Very static presentation - try incorporating more natural body movement.")
            elif avg_motion < 8:
                feedback.append("🤏 Limited movement detected - consider using more expressive gestures.")
            elif avg_motion < 20:
                feedback.append("👋 Good natural movement - you appear comfortable and engaging.")
            elif avg_motion < 35:
                feedback.append("🎭 Dynamic presentation style - you use movement effectively to engage viewers.")
            else:
                feedback.append("🏃 Very animated presentation - ensure movement doesn't distract from your message.")
            

            if motion_variance > 50:
                feedback.append("📊 Good variety in your movement patterns throughout the video.")
            elif motion_variance < 10:
                feedback.append("🔄 Consider varying your movement more throughout the presentation.")
        

        if duration > 30:
            feedback.append("🎯 For longer presentations, maintain energy through varied gestures and posture changes.")
        
        if width >= 1920:  
            feedback.append("📹 High resolution allows viewers to see subtle expressions - use this to your advantage.")
        

        import random
        general_tips = [
            "📐 Keep your shoulders square to the camera for confident posture.",
            "👁️ Make eye contact with the camera lens, not the screen.",
            "🤲 Use open palm gestures to appear more trustworthy and engaging.",
            "📏 Maintain consistent distance from the camera throughout your presentation.",
            "🎭 Let your facial expressions match the tone of your content."
        ]
        feedback.append(random.choice(general_tips))
        
        return " ".join(feedback)
        
    except Exception as e:
        print(f"Body analysis error: {e}")
        return "Could not complete body language analysis due to technical issues."
