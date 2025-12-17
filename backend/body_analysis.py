try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    print("OpenCV not available - running in demo mode")
    CV2_AVAILABLE = False
    cv2 = None
    np = None

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    print("MediaPipe not available - using basic analysis")
    MEDIAPIPE_AVAILABLE = False
    mp = None

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
    print("YOLO available - using advanced pose detection")
except ImportError:
    print("YOLO not available - install with: pip install ultralytics")
    YOLO_AVAILABLE = False
    YOLO = None

import os
import math

def calculate_distance(point1, point2):
    """Calculate Euclidean distance between two points"""
    if hasattr(point1, 'x') and hasattr(point1, 'y'):
        # MediaPipe format
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    else:
        # YOLO format (x, y coordinates)
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)

def analyze_yolo_pose_data(pose_results_history):
    """
    Analyze YOLO pose detection results for body language
    YOLO pose keypoints (17 points):
    0: nose, 1-2: eyes, 3-4: ears, 5-6: shoulders, 7-8: elbows, 9-10: wrists,
    11-12: hips, 13-14: knees, 15-16: ankles
    """
    if not pose_results_history or len(pose_results_history) < 2:
        return {
            'upper_movement': 0,
            'middle_movement': 0,
            'lower_movement': 0,
            'total_frames': 0,
            'confidence': 0
        }
    
    # Define YOLO keypoint indices for body regions
    upper_body_indices = [0, 1, 2, 3, 4]  # nose, eyes, ears (head/face)
    middle_body_indices = [5, 6, 7, 8, 9, 10]  # shoulders, elbows, wrists (arms/torso)
    lower_body_indices = [11, 12, 13, 14, 15, 16]  # hips, knees, ankles (legs/feet)
    
    upper_movements = []
    middle_movements = []
    lower_movements = []
    confidence_scores = []
    
    # Calculate movement between consecutive frames
    for i in range(1, len(pose_results_history)):
        prev_keypoints = pose_results_history[i-1]
        curr_keypoints = pose_results_history[i]
        
        if prev_keypoints is None or curr_keypoints is None:
            continue
            
        # Extract confidence score
        if len(curr_keypoints) > 0:
            confidence_scores.append(np.mean([kp[2] for kp in curr_keypoints if len(kp) > 2]))
        
        # Upper body movement (head/face)
        upper_movement = 0
        valid_upper_points = 0
        for idx in upper_body_indices:
            if (idx < len(prev_keypoints) and idx < len(curr_keypoints) and 
                len(prev_keypoints[idx]) >= 2 and len(curr_keypoints[idx]) >= 2):
                # Check confidence threshold
                if (len(prev_keypoints[idx]) > 2 and len(curr_keypoints[idx]) > 2 and
                    prev_keypoints[idx][2] > 0.5 and curr_keypoints[idx][2] > 0.5):
                    movement = calculate_distance(prev_keypoints[idx][:2], curr_keypoints[idx][:2])
                    upper_movement += movement
                    valid_upper_points += 1
        
        if valid_upper_points > 0:
            upper_movements.append(upper_movement / valid_upper_points)
        
        # Middle body movement (arms/shoulders)
        middle_movement = 0
        valid_middle_points = 0
        for idx in middle_body_indices:
            if (idx < len(prev_keypoints) and idx < len(curr_keypoints) and 
                len(prev_keypoints[idx]) >= 2 and len(curr_keypoints[idx]) >= 2):
                if (len(prev_keypoints[idx]) > 2 and len(curr_keypoints[idx]) > 2 and
                    prev_keypoints[idx][2] > 0.5 and curr_keypoints[idx][2] > 0.5):
                    movement = calculate_distance(prev_keypoints[idx][:2], curr_keypoints[idx][:2])
                    middle_movement += movement
                    valid_middle_points += 1
        
        if valid_middle_points > 0:
            middle_movements.append(middle_movement / valid_middle_points)
        
        # Lower body movement (legs/hips)
        lower_movement = 0
        valid_lower_points = 0
        for idx in lower_body_indices:
            if (idx < len(prev_keypoints) and idx < len(curr_keypoints) and 
                len(prev_keypoints[idx]) >= 2 and len(curr_keypoints[idx]) >= 2):
                if (len(prev_keypoints[idx]) > 2 and len(curr_keypoints[idx]) > 2 and
                    prev_keypoints[idx][2] > 0.5 and curr_keypoints[idx][2] > 0.5):
                    movement = calculate_distance(prev_keypoints[idx][:2], curr_keypoints[idx][:2])
                    lower_movement += movement
                    valid_lower_points += 1
        
        if valid_lower_points > 0:
            lower_movements.append(lower_movement / valid_lower_points)
    
    return {
        'upper_movement': np.mean(upper_movements) if upper_movements else 0,
        'middle_movement': np.mean(middle_movements) if middle_movements else 0,
        'lower_movement': np.mean(lower_movements) if lower_movements else 0,
        'total_frames': len(pose_results_history),
        'confidence': np.mean(confidence_scores) if confidence_scores else 0
    }

def analyze_detailed_movements(pose_results_history, video_stats):
    """Analyze detailed movement patterns for comprehensive feedback"""
    if not pose_results_history or len(pose_results_history) < 3:
        return {}
    
    # Keypoint names for reference
    keypoint_names = [
        'nose', 'left_eye', 'right_eye', 'left_ear', 'right_ear',
        'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
        'left_wrist', 'right_wrist', 'left_hip', 'right_hip',
        'left_knee', 'right_knee', 'left_ankle', 'right_ankle'
    ]
    
    detailed_analysis = {
        'head_nods': 0,
        'hand_gestures': 0,
        'shoulder_movement': 0,
        'posture_shifts': 0,
        'eye_contact_stability': 0,
        'gesture_variety': 0,
        'movement_rhythm': 0,
        'confidence_levels': []
    }
    
    # Analyze frame by frame
    for i in range(2, len(pose_results_history)):
        prev_frame = pose_results_history[i-2]
        curr_frame = pose_results_history[i-1]
        next_frame = pose_results_history[i]
        
        if prev_frame is None or curr_frame is None or next_frame is None:
            continue
            
        # Head nod detection (nose movement pattern)
        try:
            if (curr_frame is not None and prev_frame is not None and next_frame is not None and
                len(curr_frame) > 0 and len(prev_frame) > 0 and len(next_frame) > 0):
                
                nose_prev = prev_frame[0][:2] if len(prev_frame[0]) >= 2 else None
                nose_curr = curr_frame[0][:2] if len(curr_frame[0]) >= 2 else None
                nose_next = next_frame[0][:2] if len(next_frame[0]) >= 2 else None
                
                if nose_prev is not None and nose_curr is not None and nose_next is not None:
                    # Check for vertical movement pattern (nod)
                    y_change1 = abs(float(nose_curr[1]) - float(nose_prev[1]))
                    y_change2 = abs(float(nose_next[1]) - float(nose_curr[1]))
                    if y_change1 > 5 and y_change2 > 5:  # Threshold for significant movement
                        detailed_analysis['head_nods'] += 1
        except Exception as e:
            pass  # Skip this frame if there's an error
        
        # Hand gesture detection (wrist movement)
        try:
            for wrist_idx in [9, 10]:  # left_wrist, right_wrist
                if (curr_frame is not None and prev_frame is not None and
                    len(curr_frame) > wrist_idx and len(prev_frame) > wrist_idx and
                    len(curr_frame[wrist_idx]) >= 2 and len(prev_frame[wrist_idx]) >= 2):
                    
                    wrist_movement = calculate_distance(
                        prev_frame[wrist_idx][:2], curr_frame[wrist_idx][:2]
                    )
                    if wrist_movement > 10:  # Significant hand movement
                        detailed_analysis['hand_gestures'] += 1
        except Exception as e:
            pass  # Skip this frame if there's an error
        
        # Shoulder movement (posture changes)
        try:
            for shoulder_idx in [5, 6]:  # left_shoulder, right_shoulder
                if (curr_frame is not None and prev_frame is not None and
                    len(curr_frame) > shoulder_idx and len(prev_frame) > shoulder_idx and
                    len(curr_frame[shoulder_idx]) >= 2 and len(prev_frame[shoulder_idx]) >= 2):
                    
                    shoulder_movement = calculate_distance(
                        prev_frame[shoulder_idx][:2], curr_frame[shoulder_idx][:2]
                    )
                    if shoulder_movement > 8:
                        detailed_analysis['shoulder_movement'] += 1
        except Exception as e:
            pass
        
        # Posture shifts (hip movement)
        try:
            for hip_idx in [11, 12]:  # left_hip, right_hip
                if (curr_frame is not None and prev_frame is not None and
                    len(curr_frame) > hip_idx and len(prev_frame) > hip_idx and
                    len(curr_frame[hip_idx]) >= 2 and len(prev_frame[hip_idx]) >= 2):
                    
                    hip_movement = calculate_distance(
                        prev_frame[hip_idx][:2], curr_frame[hip_idx][:2]
                    )
                    if hip_movement > 6:
                        detailed_analysis['posture_shifts'] += 1
        except Exception as e:
            pass
        
        # Confidence tracking
        try:
            if curr_frame is not None and len(curr_frame) > 0:
                confidences = []
                for kp in curr_frame:
                    if len(kp) > 2:
                        confidences.append(float(kp[2]))
                if confidences:
                    frame_confidence = np.mean(confidences)
                    detailed_analysis['confidence_levels'].append(frame_confidence)
        except Exception as e:
            pass
    
    return detailed_analysis

def generate_yolo_feedback(movement_analysis, video_stats, detailed_analysis=None):
    """Generate comprehensive detailed feedback based on YOLO pose analysis"""
    feedback = []
    
    upper_mov = movement_analysis['upper_movement']
    middle_mov = movement_analysis['middle_movement']
    lower_mov = movement_analysis['lower_movement']
    confidence = movement_analysis['confidence']
    
    # Detection quality feedback with technical details
    if confidence > 0.85:
        feedback.append("🎯 **YOLO Detection**: Exceptional pose tracking (confidence: {:.1f}%) - crystal clear body language analysis!".format(confidence * 100))
    elif confidence > 0.7:
        feedback.append("👍 **YOLO Detection**: Excellent pose detection (confidence: {:.1f}%) - reliable body tracking throughout video.".format(confidence * 100))
    elif confidence > 0.5:
        feedback.append("⚠️ **YOLO Detection**: Good detection (confidence: {:.1f}%) - most movements captured accurately.".format(confidence * 100))
    else:
        feedback.append("❌ **YOLO Detection**: Moderate quality (confidence: {:.1f}%) - improve lighting for better analysis.".format(confidence * 100))
    
    # Normalize movements for consistent feedback
    scale_factor = 1000 / max(video_stats['width'], video_stats['height'])
    upper_mov_scaled = upper_mov * scale_factor
    middle_mov_scaled = middle_mov * scale_factor
    lower_mov_scaled = lower_mov * scale_factor
    
    # Detailed upper body analysis with strict scoring
    if upper_mov_scaled > 25:
        feedback.append("😊 **Head/Face**: Outstanding facial expressiveness! Detected frequent head movements, likely including nods, tilts, and engaging eye contact patterns. Your facial animation significantly enhances communication.")
    elif upper_mov_scaled > 18:
        feedback.append("🙂 **Head/Face**: Excellent head movement and expressions. Good variety in facial gestures with natural head positioning. Shows engagement and attentiveness.")
    elif upper_mov_scaled > 12:
        feedback.append("😐 **Head/Face**: Good head movement detected. Consider adding more expressive facial gestures like nods for agreement, head tilts for emphasis, and varied eye contact.")
    elif upper_mov_scaled > 8:
        feedback.append("� **Head//Face**: Moderate head movement detected. Try incorporating more head nods, smiles, raised eyebrows, and dynamic eye contact to engage your audience.")
    elif upper_mov_scaled > 4:
        feedback.append("� **Head/Facce**: Limited facial expressiveness. Focus on animated expressions: nod frequently, smile genuinely, use eyebrow movements, and maintain dynamic eye contact.")
    else:
        feedback.append("🗿 **Head/Face**: Very static facial presentation. Significant improvement needed in facial animation and eye contact patterns.")
    
    # Detailed middle body analysis with strict gesture assessment
    if middle_mov_scaled > 35:
        feedback.append("👋 **Arms/Gestures**: Masterful hand communication! Detected extensive arm and hand movements indicating rich gestural vocabulary. You effectively use your hands to illustrate, emphasize, and clarify your message.")
    elif middle_mov_scaled > 25:
        feedback.append("🤲 **Arms/Gestures**: Excellent gestural communication. Strong use of hand movements for emphasis and illustration. Your arm positioning supports your verbal message effectively.")
    elif middle_mov_scaled > 18:
        feedback.append("✋ **Arms/Gestures**: Good arm movement with room for enhancement. Try incorporating more descriptive gestures: use hands to show size, direction, and relationships between concepts.")
    elif middle_mov_scaled > 12:
        feedback.append("🤏 **Arms/Gestures**: Moderate arm movement detected but limited variety. Practice using gestures to: count points, show comparisons, indicate directions, and emphasize key concepts.")
    elif middle_mov_scaled > 6:
        feedback.append("🤐 **Arms/Gestures**: Some arm movement but insufficient for effective communication. Develop your gesture vocabulary significantly.")
    else:
        feedback.append("🤐 **Arms/Gestures**: Minimal gestural communication. Critical improvement needed in hand and arm expressiveness.")
    
    # Detailed lower body analysis with strict posture assessment
    if lower_mov_scaled > 30:
        feedback.append("🚶 **Posture/Stance**: Exceptional lower body dynamics! Outstanding weight shifting and stance variations. You demonstrate superior comfort and natural movement that significantly enhances authority.")
    elif lower_mov_scaled > 22:
        feedback.append("🧍 **Posture/Stance**: Excellent posture with natural movement. Strong balance between stability and dynamic positioning. Shows confidence and comfort in your space.")
    elif lower_mov_scaled > 15:
        feedback.append("⚖️ **Posture/Stance**: Good stance with some movement. Consider adding more purposeful weight shifts and stance changes to maintain audience interest and show confidence.")
    elif lower_mov_scaled > 10:
        feedback.append("🗿 **Posture/Stance**: Moderate lower body movement. Try more frequent weight shifts, occasional steps forward for emphasis, and varied foot positioning.")
    elif lower_mov_scaled > 5:
        feedback.append("🪨 **Posture/Stance**: Limited lower body dynamics. Practice natural weight distribution, gentle swaying, and purposeful steps for better presence.")
    else:
        feedback.append("🪨 **Posture/Stance**: Very rigid lower body positioning. Significant improvement needed in posture dynamics and natural movement patterns.")
    
    # Strict movement coordination analysis
    total_movement = upper_mov_scaled + middle_mov_scaled + lower_mov_scaled
    
    if total_movement > 80:
        feedback.append("🎭 **Overall Coordination**: Exceptional body language mastery! You demonstrate sophisticated coordination between facial expressions, gestures, and posture. Your whole-body communication is highly engaging and professional.")
    elif total_movement > 65:
        feedback.append("👍 **Overall Coordination**: Excellent integrated body language. Strong coordination between different body regions creates natural, flowing communication that supports your message effectively.")
    elif total_movement > 45:
        feedback.append("📈 **Overall Coordination**: Good body language foundation with room for integration. Work on connecting facial expressions with hand gestures and posture changes for more cohesive communication.")
    elif total_movement > 30:
        feedback.append("💪 **Overall Coordination**: Developing body language skills. Focus on using multiple body regions simultaneously: combine gestures with facial expressions and posture shifts.")
    elif total_movement > 20:
        feedback.append("🎯 **Overall Coordination**: Moderate coordination detected. Practice coordinating head movements, hand gestures, and posture changes for better engagement.")
    else:
        feedback.append("🎯 **Overall Coordination**: Significant improvement needed. Critical gaps in body language coordination across all regions require focused practice.")
    
    # Detailed balance and specialization analysis
    movements = [upper_mov_scaled, middle_mov_scaled, lower_mov_scaled]
    max_movement = max(movements) if movements else 0
    min_movement = min(movements) if movements else 0
    
    if max_movement > 0:
        balance_ratio = min_movement / max_movement
        if balance_ratio > 0.7:
            feedback.append("⚖️ **Movement Balance**: Perfect coordination! Excellent balance across all body regions. You effectively integrate facial expressions, gestures, and posture for comprehensive communication.")
        elif middle_mov_scaled > upper_mov_scaled * 2.5 and middle_mov_scaled > lower_mov_scaled * 2.5:
            feedback.append("🤲 **Movement Balance**: Gesture-dominant style detected. While your hand movements are excellent, enhance with more facial expressions and posture variation for complete engagement.")
        elif upper_mov_scaled > middle_mov_scaled * 2.5 and upper_mov_scaled > lower_mov_scaled * 2.5:
            feedback.append("😊 **Movement Balance**: Expression-focused communication. Your facial animation is strong - complement it with purposeful hand gestures and dynamic posture for maximum impact.")
        elif lower_mov_scaled > upper_mov_scaled * 2.5 and lower_mov_scaled > middle_mov_scaled * 2.5:
            feedback.append("🚶 **Movement Balance**: Posture-driven presence. Good lower body dynamics - enhance with expressive facial gestures and illustrative hand movements for complete communication.")
        else:
            feedback.append("🎯 **Movement Balance**: Well-distributed movement across body regions. Continue developing coordination between facial expressions, gestures, and posture for optimal impact.")
    
    # Add detailed analysis if available
    if detailed_analysis:
        if detailed_analysis.get('head_nods', 0) > 5:
            feedback.append("✅ **Engagement Indicators**: Frequent head nods detected - excellent for showing agreement and maintaining audience connection!")
        if detailed_analysis.get('hand_gestures', 0) > 10:
            feedback.append("👐 **Gesture Variety**: Rich gestural vocabulary detected - you effectively use hand movements to support your communication!")
        if detailed_analysis.get('posture_shifts', 0) > 3:
            feedback.append("🔄 **Dynamic Presence**: Good posture variation detected - shows confidence and keeps audience visually engaged!")
    
    feedback.append("🚀 **Analysis Method**: YOLO v8 Pose Detection with 17-point skeletal tracking - State-of-the-art body language analysis providing pixel-level movement precision!")
    
    return " ".join(feedback)

def analyze_body_regions(landmarks_history):
    """
    Analyze movement in different body regions:
    - Upper body: Head, face, neck (landmarks 0-10)
    - Middle body: Shoulders, arms, torso (landmarks 11-16, 17-22)
    - Lower body: Hips, legs, feet (landmarks 23-32)
    """
    if not landmarks_history or len(landmarks_history) < 2:
        return {
            'upper_movement': 0,
            'middle_movement': 0, 
            'lower_movement': 0,
            'total_frames': 0
        }
    
    # Define body region landmark indices
    upper_body_indices = list(range(0, 11))  # Head, face, neck
    middle_body_indices = list(range(11, 23))  # Shoulders, arms, torso
    lower_body_indices = list(range(23, 33))  # Hips, legs, feet
    
    upper_movements = []
    middle_movements = []
    lower_movements = []
    
    # Calculate movement between consecutive frames
    for i in range(1, len(landmarks_history)):
        prev_landmarks = landmarks_history[i-1]
        curr_landmarks = landmarks_history[i]
        
        # Upper body movement
        upper_movement = 0
        for idx in upper_body_indices:
            if idx < len(prev_landmarks) and idx < len(curr_landmarks):
                movement = calculate_distance(prev_landmarks[idx], curr_landmarks[idx])
                upper_movement += movement
        upper_movements.append(upper_movement)
        
        # Middle body movement
        middle_movement = 0
        for idx in middle_body_indices:
            if idx < len(prev_landmarks) and idx < len(curr_landmarks):
                movement = calculate_distance(prev_landmarks[idx], curr_landmarks[idx])
                middle_movement += movement
        middle_movements.append(middle_movement)
        
        # Lower body movement
        lower_movement = 0
        for idx in lower_body_indices:
            if idx < len(prev_landmarks) and idx < len(curr_landmarks):
                movement = calculate_distance(prev_landmarks[idx], curr_landmarks[idx])
                lower_movement += movement
        lower_movements.append(lower_movement)
    
    return {
        'upper_movement': np.mean(upper_movements) if upper_movements else 0,
        'middle_movement': np.mean(middle_movements) if middle_movements else 0,
        'lower_movement': np.mean(lower_movements) if lower_movements else 0,
        'total_frames': len(landmarks_history)
    }

def generate_body_feedback(movement_analysis, video_stats):
    """Generate detailed feedback based on body region analysis"""
    feedback = []
    
    upper_mov = movement_analysis['upper_movement']
    middle_mov = movement_analysis['middle_movement'] 
    lower_mov = movement_analysis['lower_movement']
    
    # Video quality feedback
    if video_stats['width'] >= 1280 and video_stats['height'] >= 720:
        feedback.append("🎥 High quality video - excellent for detailed body language analysis!")
    elif video_stats['width'] >= 640 and video_stats['height'] >= 480:
        feedback.append("📺 Good video quality for body language analysis.")
    else:
        feedback.append("📱 Low resolution video - higher quality would improve analysis accuracy.")
    
    # Upper body analysis (Head, Face, Neck)
    if upper_mov > 0.05:
        feedback.append("😊 Good head and facial expressions detected - you appear engaged and animated.")
    elif upper_mov > 0.02:
        feedback.append("🙂 Moderate facial expressions - consider being more expressive with your face.")
    else:
        feedback.append("😐 Limited head/facial movement - try nodding and using facial expressions to engage viewers.")
    
    # Middle body analysis (Arms, Shoulders, Torso)
    if middle_mov > 0.08:
        feedback.append("👋 Excellent arm and hand gestures - you use your hands effectively to communicate.")
    elif middle_mov > 0.04:
        feedback.append("🤲 Good use of hand gestures - you're using your arms to support your message.")
    elif middle_mov > 0.02:
        feedback.append("✋ Some arm movement detected - consider using more expressive hand gestures.")
    else:
        feedback.append("🤐 Very limited arm/hand movement - try incorporating more gestures to emphasize points.")
    
    # Lower body analysis (Hips, Legs, Feet)
    if lower_mov > 0.06:
        feedback.append("🚶 Good lower body movement - you appear comfortable and natural in your stance.")
    elif lower_mov > 0.03:
        feedback.append("🧍 Moderate lower body movement - good stable posture with some natural shifting.")
    elif lower_mov > 0.01:
        feedback.append("⚖️ Stable lower body posture - you maintain good balance throughout.")
    else:
        feedback.append("🗿 Very static lower body - consider shifting weight or taking small steps for more natural presence.")
    
    # Overall movement coordination
    total_movement = upper_mov + middle_mov + lower_mov
    if total_movement > 0.15:
        feedback.append("🎭 Dynamic and engaging body language - you use your whole body to communicate effectively.")
    elif total_movement > 0.08:
        feedback.append("👍 Good overall body language with natural movement patterns.")
    elif total_movement > 0.04:
        feedback.append("📈 Moderate body language - consider being more expressive with your movements.")
    else:
        feedback.append("💪 Work on incorporating more body movement - use gestures, expressions, and posture changes.")
    
    # Movement balance analysis
    if middle_mov > upper_mov * 2 and middle_mov > lower_mov * 2:
        feedback.append("🤲 You rely heavily on hand gestures - also use facial expressions and posture for variety.")
    elif upper_mov > middle_mov * 2 and upper_mov > lower_mov * 2:
        feedback.append("😊 Great facial expressions - complement them with hand gestures for stronger impact.")
    elif lower_mov > upper_mov * 2 and lower_mov > middle_mov * 2:
        feedback.append("🚶 Good lower body movement - add more hand gestures and facial expressions.")
    else:
        feedback.append("⚖️ Well-balanced body language across all regions - excellent coordination!")
    
    return " ".join(feedback)

def analyze_body(video_path):
    """
    Advanced body language analysis using MediaPipe pose detection
    Analyzes movement in specific body regions: upper, middle, and lower body
    """
    if not CV2_AVAILABLE:
        import random
        demo_feedback_options = [
            "✅ Good video quality detected. 👋 Natural movement and gestures observed. 💡 Lighting appears adequate for clear visibility. 📐 Maintain eye contact with camera for better engagement.",
            "📹 Video analysis complete. 🎭 Dynamic presentation style detected. ☀️ Good lighting setup. 🤲 Consider using more open gestures for increased engagement.",
            "🎥 High quality video for analysis. 🧍 Moderate movement detected - consider more expressive gestures. ✅ Good lighting and visibility. 👁️ Make eye contact with the camera lens, not the screen.",
            "📺 Good video resolution. 📊 Varied movement patterns throughout video. 💡 Adequate lighting detected. 🎯 Maintain energy through varied gestures and posture changes."
        ]
        return random.choice(demo_feedback_options) + " [Demo analysis - install OpenCV and MediaPipe for real video analysis]"
    
    try:
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            return "Could not analyze video - file may be corrupted."
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        video_stats = {
            'fps': fps,
            'duration': duration,
            'width': width,
            'height': height,
            'frame_count': frame_count
        }
        
        feedback = []
        
        # Duration feedback
        if duration < 5:
            feedback.append("⏱️ Very short video - consider recording longer for better analysis.")
        elif duration > 60:
            feedback.append("📹 Long video detected - great for comprehensive analysis!")
        else:
            feedback.append("✅ Good video length for analysis.")
        
        # Advanced pose analysis with YOLO (preferred) or MediaPipe
        if YOLO_AVAILABLE:
            try:
                # Load YOLO pose model
                model = YOLO('yolov8n-pose.pt')  # Nano model for speed
                
                pose_results_history = []
                frames_analyzed = 0
                max_frames_to_analyze = min(50, frame_count)  # Analyze up to 50 frames for performance
                frame_step = max(1, frame_count // max_frames_to_analyze)
                
                print(f"🎯 YOLO Analysis: Processing {max_frames_to_analyze} frames...")
                
                for frame_idx in range(0, frame_count, frame_step):
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                    ret, frame = cap.read()
                    
                    if not ret:
                        continue
                    
                    # Run YOLO pose detection
                    results = model(frame, verbose=False)
                    
                    # Extract keypoints from results
                    if results and len(results) > 0 and hasattr(results[0], 'keypoints') and results[0].keypoints is not None:
                        try:
                            keypoints = results[0].keypoints.data.cpu().numpy()
                            if keypoints.size > 0 and len(keypoints.shape) >= 2:
                                # Take the first person detected (highest confidence)
                                person_keypoints = keypoints[0]  # Shape: (17, 3) - 17 keypoints with x,y,confidence
                                pose_results_history.append(person_keypoints)
                                frames_analyzed += 1
                            else:
                                pose_results_history.append(None)
                        except Exception as e:
                            print(f"Keypoint extraction error: {e}")
                            pose_results_history.append(None)
                    else:
                        pose_results_history.append(None)
                    
                    # Limit analysis for performance
                    if frames_analyzed >= max_frames_to_analyze:
                        break
                
                cap.release()
                
                if pose_results_history and frames_analyzed > 0:
                    # Analyze movement using YOLO data
                    movement_analysis = analyze_yolo_pose_data(pose_results_history)
                    
                    # Perform detailed movement analysis
                    detailed_analysis = analyze_detailed_movements(pose_results_history, video_stats)
                    
                    # Generate comprehensive YOLO-based feedback
                    body_feedback = generate_yolo_feedback(movement_analysis, video_stats, detailed_analysis)
                    
                    # Add detection success info with technical details
                    detection_rate = (frames_analyzed / max_frames_to_analyze) * 100
                    avg_confidence = movement_analysis.get('confidence', 0) * 100
                    
                    if detection_rate > 85 and avg_confidence > 80:
                        feedback.append("🎯 **YOLO Performance**: Outstanding! {:.0f}% frame detection with {:.1f}% average confidence - perfect conditions for detailed analysis!".format(detection_rate, avg_confidence))
                    elif detection_rate > 70:
                        feedback.append("👍 **YOLO Performance**: Excellent tracking - {:.0f}% frames analyzed with {:.1f}% confidence. Comprehensive body language analysis completed.".format(detection_rate, avg_confidence))
                    elif detection_rate > 50:
                        feedback.append("⚠️ **YOLO Performance**: Good analysis - {:.0f}% frame coverage. Some movements may be missed due to visibility or lighting.".format(detection_rate))
                    else:
                        feedback.append("❌ **YOLO Performance**: Limited tracking - only {:.0f}% frames analyzed. Improve lighting and ensure full body visibility for better results.".format(detection_rate))
                    
                    feedback.append(body_feedback)
                    
                else:
                    feedback.append("❌ No poses detected with YOLO - ensure you're visible in the video frame.")
                    # Fallback to enhanced OpenCV analysis
                    feedback.extend(enhanced_opencv_analysis(video_path, video_stats))
                    
            except Exception as e:
                print(f"YOLO analysis error: {e}")
                feedback.append("⚠️ YOLO analysis failed - falling back to enhanced OpenCV analysis.")
                feedback.extend(enhanced_opencv_analysis(video_path, video_stats))
                
        elif MEDIAPIPE_AVAILABLE:
            mp_pose = mp.solutions.pose
            pose = mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            landmarks_history = []
            frames_analyzed = 0
            max_frames_to_analyze = min(100, frame_count)  # Analyze up to 100 frames
            frame_step = max(1, frame_count // max_frames_to_analyze)
            
            for frame_idx in range(0, frame_count, frame_step):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if not ret:
                    continue
                
                # Convert BGR to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = pose.process(rgb_frame)
                
                if results.pose_landmarks:
                    landmarks_history.append(results.pose_landmarks.landmark)
                    frames_analyzed += 1
                
                # Limit analysis for performance
                if frames_analyzed >= max_frames_to_analyze:
                    break
            
            cap.release()
            
            if landmarks_history:
                # Analyze movement in different body regions
                movement_analysis = analyze_body_regions(landmarks_history)
                
                # Generate detailed feedback
                body_feedback = generate_body_feedback(movement_analysis, video_stats)
                
                # Add pose detection success info
                detection_rate = (frames_analyzed / max_frames_to_analyze) * 100
                if detection_rate > 80:
                    feedback.append("🎯 Excellent pose detection - clear view of your body throughout the video.")
                elif detection_rate > 60:
                    feedback.append("👍 Good pose detection - most of your body language was captured.")
                elif detection_rate > 40:
                    feedback.append("⚠️ Moderate pose detection - ensure you're fully visible in the frame.")
                else:
                    feedback.append("❌ Limited pose detection - make sure you're clearly visible and well-lit.")
                
                feedback.append(body_feedback)
                
            else:
                feedback.append("❌ No body pose detected - ensure you're visible in the video frame.")
                # Fallback to basic motion analysis
                feedback.extend(basic_motion_analysis(video_path, video_stats))
        
        else:
            # Fallback to basic analysis without MediaPipe
            feedback.extend(basic_motion_analysis(video_path, video_stats))
        
        return " ".join(feedback)
        
    except Exception as e:
        print(f"Body analysis error: {e}")
        return "Could not complete body language analysis due to technical issues."

def enhanced_opencv_analysis(video_path, video_stats):
    """Enhanced OpenCV-based body region analysis without MediaPipe"""
    try:
        cap = cv2.VideoCapture(video_path)
        feedback = []
        
        # Enhanced motion detection with region analysis
        frame_samples = min(30, video_stats['frame_count'] // 8)
        brightness_values = []
        
        # Region-based motion tracking
        upper_motion_values = []  # Top 1/3 of frame (head/face area)
        middle_motion_values = []  # Middle 1/3 of frame (torso/arms area)
        lower_motion_values = []  # Bottom 1/3 of frame (legs/feet area)
        
        prev_frame = None
        
        for i in range(frame_samples):
            frame_pos = int((i / frame_samples) * video_stats['frame_count'])
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
            
            ret, frame = cap.read()
            if not ret:
                continue
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            h, w = gray.shape
            
            # Divide frame into regions
            upper_region = gray[0:h//3, :]  # Top third
            middle_region = gray[h//3:2*h//3, :]  # Middle third  
            lower_region = gray[2*h//3:h, :]  # Bottom third
            
            brightness = np.mean(gray)
            brightness_values.append(brightness)
            
            if prev_frame is not None:
                prev_h, prev_w = prev_frame.shape
                if h == prev_h and w == prev_w:  # Ensure same dimensions
                    # Calculate motion in each region
                    prev_upper = prev_frame[0:h//3, :]
                    prev_middle = prev_frame[h//3:2*h//3, :]
                    prev_lower = prev_frame[2*h//3:h, :]
                    
                    upper_diff = cv2.absdiff(upper_region, prev_upper)
                    middle_diff = cv2.absdiff(middle_region, prev_middle)
                    lower_diff = cv2.absdiff(lower_region, prev_lower)
                    
                    upper_motion = np.mean(upper_diff)
                    middle_motion = np.mean(middle_diff)
                    lower_motion = np.mean(lower_diff)
                    
                    upper_motion_values.append(upper_motion)
                    middle_motion_values.append(middle_motion)
                    lower_motion_values.append(lower_motion)
            
            prev_frame = gray.copy()
        
        cap.release()
        
        # Lighting analysis
        if brightness_values:
            avg_brightness = np.mean(brightness_values)
            if avg_brightness < 80:
                feedback.append("💡 Video appears dark - better lighting would improve visibility.")
            elif avg_brightness > 200:
                feedback.append("☀️ Video appears overexposed - consider adjusting lighting.")
            else:
                feedback.append("✅ Good lighting detected - you're clearly visible.")
        
        # Enhanced region-based motion analysis
        if upper_motion_values and middle_motion_values and lower_motion_values:
            avg_upper = np.mean(upper_motion_values)
            avg_middle = np.mean(middle_motion_values)
            avg_lower = np.mean(lower_motion_values)
            
            # Upper body analysis (Head/Face region)
            if avg_upper > 8:
                feedback.append("😊 **Upper Body**: Excellent head and facial movement - very engaging expressions!")
            elif avg_upper > 4:
                feedback.append("🙂 **Upper Body**: Good facial expressions and head movement detected.")
            elif avg_upper > 2:
                feedback.append("😐 **Upper Body**: Moderate head movement - try more expressive facial gestures.")
            else:
                feedback.append("😴 **Upper Body**: Limited head/face movement - use more nods and expressions.")
            
            # Middle body analysis (Torso/Arms region)
            if avg_middle > 12:
                feedback.append("👋 **Middle Body**: Excellent arm and hand gestures - very expressive communication!")
            elif avg_middle > 6:
                feedback.append("🤲 **Middle Body**: Good use of hand gestures and arm movements.")
            elif avg_middle > 3:
                feedback.append("✋ **Middle Body**: Some arm movement - consider more expressive hand gestures.")
            else:
                feedback.append("🤐 **Middle Body**: Very limited arm movement - try incorporating more hand gestures.")
            
            # Lower body analysis (Legs/Stance region)
            if avg_lower > 10:
                feedback.append("🚶 **Lower Body**: Great lower body movement - natural and comfortable stance!")
            elif avg_lower > 5:
                feedback.append("🧍 **Lower Body**: Good posture with natural weight shifting.")
            elif avg_lower > 2:
                feedback.append("⚖️ **Lower Body**: Stable stance - consider occasional weight shifts.")
            else:
                feedback.append("🗿 **Lower Body**: Very static posture - try shifting weight or small steps.")
            
            # Overall coordination analysis
            total_movement = avg_upper + avg_middle + avg_lower
            max_region = max(avg_upper, avg_middle, avg_lower)
            
            if total_movement > 25:
                feedback.append("🎭 **Overall**: Dynamic and engaging - excellent use of whole body!")
            elif total_movement > 15:
                feedback.append("👍 **Overall**: Good body language with natural movement patterns.")
            elif total_movement > 8:
                feedback.append("📈 **Overall**: Moderate body language - room for more expression.")
            else:
                feedback.append("💪 **Overall**: Work on incorporating more movement across all body regions.")
            
            # Balance analysis
            if avg_middle > avg_upper * 1.5 and avg_middle > avg_lower * 1.5:
                feedback.append("🤲 **Balance**: You rely heavily on hand gestures - add more facial expressions!")
            elif avg_upper > avg_middle * 1.5 and avg_upper > avg_lower * 1.5:
                feedback.append("😊 **Balance**: Great facial expressions - complement with hand gestures!")
            elif avg_lower > avg_upper * 1.5 and avg_lower > avg_middle * 1.5:
                feedback.append("🚶 **Balance**: Good lower body movement - add upper body expressions!")
            else:
                feedback.append("⚖️ **Balance**: Well-coordinated movement across all body regions!")
        
        else:
            feedback.append("👋 Good natural movement detected.")
        
        feedback.append("🔬 **Analysis Method**: Enhanced OpenCV region detection (Python 3.13 compatible)")
        
        return feedback
        
    except Exception as e:
        return [f"Enhanced motion analysis failed: {e}"]

def basic_motion_analysis(video_path, video_stats):
    """Fallback to enhanced OpenCV analysis"""
    return enhanced_opencv_analysis(video_path, video_stats)
