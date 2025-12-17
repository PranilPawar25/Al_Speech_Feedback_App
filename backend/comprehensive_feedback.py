def generate_overall_feedback(transcription, grammar_feedback, body_feedback, analysis_mode='full'):
    """
    Generate comprehensive feedback with separate scores for each category
    Supports both 'full' and 'vocal' analysis modes
    """
    feedback_sections = []
    
    # Speech analysis
    word_count = len(transcription.split()) if transcription else 0
    
    if word_count == 0:
        speech_clarity = "❌ No clear speech detected. Ensure you're speaking clearly and the audio quality is good."
        speech_score = 20
    elif word_count < 10:
        speech_clarity = "⚠️ Very brief speech detected. Consider speaking for longer to get better feedback."
        speech_score = 40
    elif word_count < 30:
        speech_clarity = "📝 Short speech segment analyzed. Your speech was clear enough for transcription."
        speech_score = 65
    elif word_count < 50:
        speech_clarity = "✅ Good speech length and clarity detected."
        speech_score = 80
    else:
        speech_clarity = "🌟 Excellent speech length and clarity - comprehensive analysis possible."
        speech_score = 95
    
    feedback_sections.append(f"**Speech Clarity:** {speech_clarity}")
    
    # Grammar analysis
    if isinstance(grammar_feedback, list):
        if len(grammar_feedback) == 0:
            grammar_summary = "✅ Excellent grammar - no issues detected!"
            grammar_score = 95
        elif len(grammar_feedback) <= 1:
            grammar_summary = f"👍 Very good grammar with minimal issues ({len(grammar_feedback)} issue). Minor refinement suggested."
            grammar_score = 85
        elif len(grammar_feedback) <= 2:
            grammar_summary = f"⚠️ Minor grammar issues found ({len(grammar_feedback)} issues). Review the suggestions above."
            grammar_score = 75
        elif len(grammar_feedback) <= 4:
            grammar_summary = f"📝 Several grammar issues detected ({len(grammar_feedback)} issues). Focus on proofreading your speech."
            grammar_score = 60
        else:
            grammar_summary = f"❌ Multiple grammar issues detected ({len(grammar_feedback)} issues). Significant improvement needed."
            grammar_score = 40
    else:
        grammar_summary = "Could not analyze grammar."
        grammar_score = 70
    
    feedback_sections.append(f"**Grammar:** {grammar_summary}")
    
    # Body language analysis with enhanced scoring (only for full mode)
    if analysis_mode == 'full' and body_feedback is not None:
        body_score = calculate_body_language_score(body_feedback)
        
        if body_score >= 90:
            body_summary = "🌟 Outstanding body language - exceptional presence and engagement!"
        elif body_score >= 80:
            body_summary = "✅ Excellent body language - strong presence with minor areas for enhancement."
        elif body_score >= 70:
            body_summary = "👍 Good body language with room for improvement in specific areas."
        elif body_score >= 60:
            body_summary = "📈 Moderate body language - focus on developing more expressive movements."
        else:
            body_summary = "💪 Significant improvement needed in body language and presence."
        
        feedback_sections.append(f"**Body Language:** {body_summary}")
        
        # Calculate overall score for full analysis
        total_score = round((speech_score * 0.35) + (grammar_score * 0.25) + (body_score * 0.40))
    else:
        # Vocal-only mode - no body language analysis
        body_score = None
        
        # Add vocal tone analysis feedback
        vocal_tone_score = calculate_vocal_tone_score(transcription)
        
        if vocal_tone_score >= 90:
            tone_summary = "🎵 Excellent vocal tone and delivery - very engaging and clear!"
        elif vocal_tone_score >= 80:
            tone_summary = "🎤 Good vocal tone with strong clarity and engagement."
        elif vocal_tone_score >= 70:
            tone_summary = "📢 Moderate vocal tone - room for improvement in delivery."
        elif vocal_tone_score >= 60:
            tone_summary = "🔊 Basic vocal delivery - focus on tone variation and clarity."
        else:
            tone_summary = "📣 Significant improvement needed in vocal tone and delivery."
        
        feedback_sections.append(f"**Vocal Tone & Delivery:** {tone_summary}")
        
        # Calculate overall score for vocal-only analysis (speech 50%, grammar 30%, tone 20%)
        total_score = round((speech_score * 0.50) + (grammar_score * 0.30) + (vocal_tone_score * 0.20))
        body_score = vocal_tone_score  # Use tone score for display purposes
    
    # Overall assessment
    if total_score >= 90:
        overall = "🌟 **Outstanding Performance!** You demonstrated exceptional speaking skills across all areas."
    elif total_score >= 80:
        overall = "🎯 **Excellent Performance!** You showed strong skills with minor areas for refinement."
    elif total_score >= 70:
        overall = "👍 **Good Performance!** You're doing well with some areas for improvement."
    elif total_score >= 60:
        overall = "📈 **Developing Skills.** Focus on the specific feedback to improve your speaking."
    elif total_score >= 50:
        overall = "💪 **Keep Practicing!** There's room for improvement in multiple areas."
    else:
        overall = "🎯 **Focus on Fundamentals.** Concentrate on building core speaking skills."
    
    # Generate recommendations
    recommendations = []
    if word_count < 30:
        recommendations.append("Practice speaking for longer periods to develop fluency")
    if isinstance(grammar_feedback, list) and len(grammar_feedback) > 2:
        recommendations.append("Review grammar rules and practice proofreading")
    if body_score < 70:
        recommendations.append("Practice in front of a mirror to improve body language")
    if speech_score < 70:
        recommendations.append("Work on speech clarity and articulation")
    if total_score < 70:
        recommendations.append("Record multiple practice sessions to track improvement")
    
    if recommendations:
        rec_text = "**Key Recommendations:** " + ", ".join(recommendations)
        feedback_sections.append(rec_text)
    
    return {
        'overall_assessment': overall,
        'score': f"{total_score}/100",
        'speech_score': speech_score,
        'grammar_score': grammar_score,
        'body_score': body_score,
        'detailed_feedback': feedback_sections,
        'word_count': word_count,
        'grammar_issues': len(grammar_feedback) if isinstance(grammar_feedback, list) else 0
    }

def calculate_body_language_score(body_feedback):
    """Calculate strict body language score based on detailed feedback analysis"""
    if not body_feedback:
        return 45
    
    feedback_lower = body_feedback.lower()
    score = 40  # Stricter base score
    
    # YOLO Detection Quality (0-20 points)
    if 'confidence:' in feedback_lower:
        import re
        confidence_match = re.search(r'confidence:\s*(\d+\.?\d*)%', feedback_lower)
        if confidence_match:
            confidence = float(confidence_match.group(1))
            if confidence >= 90:
                score += 20
            elif confidence >= 80:
                score += 15
            elif confidence >= 70:
                score += 10
            elif confidence >= 60:
                score += 5
    
    # Movement Quality Analysis (0-25 points)
    movement_scores = 0
    
    # Upper body (head/face) - max 8 points
    if 'outstanding facial' in feedback_lower or 'masterful' in feedback_lower:
        movement_scores += 8
    elif 'excellent head' in feedback_lower or 'excellent facial' in feedback_lower:
        movement_scores += 6
    elif 'good head' in feedback_lower or 'good facial' in feedback_lower:
        movement_scores += 4
    elif 'moderate head' in feedback_lower:
        movement_scores += 2
    elif 'limited head' in feedback_lower or 'static facial' in feedback_lower:
        movement_scores += 0
    
    # Middle body (arms/gestures) - max 10 points
    if 'masterful hand' in feedback_lower or 'outstanding hand' in feedback_lower:
        movement_scores += 10
    elif 'excellent arm' in feedback_lower or 'excellent use of hand' in feedback_lower:
        movement_scores += 8
    elif 'good use of hand' in feedback_lower or 'good arm' in feedback_lower:
        movement_scores += 6
    elif 'some arm movement' in feedback_lower:
        movement_scores += 3
    elif 'limited arm' in feedback_lower or 'minimal gestural' in feedback_lower:
        movement_scores += 1
    
    # Lower body (posture/stance) - max 7 points
    if 'excellent lower body' in feedback_lower or 'dynamic lower body' in feedback_lower:
        movement_scores += 7
    elif 'good posture' in feedback_lower or 'good lower body' in feedback_lower:
        movement_scores += 5
    elif 'stable stance' in feedback_lower or 'moderate lower body' in feedback_lower:
        movement_scores += 3
    elif 'static posture' in feedback_lower or 'rigid' in feedback_lower:
        movement_scores += 1
    
    score += movement_scores
    
    # Coordination and Balance (0-15 points)
    if 'excellent balance' in feedback_lower or 'well-coordinated movement' in feedback_lower:
        score += 15
    elif 'good coordination' in feedback_lower or 'natural coordination' in feedback_lower:
        score += 12
    elif 'moderate coordination' in feedback_lower:
        score += 8
    elif 'heavy reliance' in feedback_lower or 'unbalanced' in feedback_lower:
        score += 4
    
    # Overall Performance Bonus/Penalty (0-10 points)
    if 'highly dynamic and engaging' in feedback_lower or 'exceptional' in feedback_lower:
        score += 10
    elif 'excellent body language' in feedback_lower or 'sophisticated coordination' in feedback_lower:
        score += 8
    elif 'good body language' in feedback_lower:
        score += 5
    elif 'moderate body language' in feedback_lower:
        score += 2
    elif 'significant opportunity' in feedback_lower or 'focus on fundamentals' in feedback_lower:
        score -= 5
    
    # Strict penalties for poor performance
    penalty_keywords = {
        'very static': -10, 'rigid lower body': -8, 'minimal gestural': -8,
        'very limited': -6, 'static presentation': -6, 'needs work': -5,
        'significant improvement needed': -8, 'poor': -10
    }
    
    for keyword, penalty in penalty_keywords.items():
        if keyword in feedback_lower:
            score += penalty
    
    # Ensure strict bounds - no perfect scores unless truly exceptional
    return max(25, min(95, score))

def calculate_vocal_tone_score(transcription):
    """Calculate vocal tone and delivery score based on transcription analysis"""
    if not transcription:
        return 45
    
    score = 60  # Base score for vocal-only analysis
    
    # Analyze transcription for vocal quality indicators
    text_lower = transcription.lower()
    word_count = len(transcription.split())
    
    # Length and fluency (0-15 points)
    if word_count >= 50:
        score += 15
    elif word_count >= 30:
        score += 12
    elif word_count >= 20:
        score += 8
    elif word_count >= 10:
        score += 5
    
    # Variety and engagement indicators (0-10 points)
    engagement_words = ['excited', 'pleased', 'thank you', 'welcome', 'important', 'valuable', 'interesting']
    engagement_count = sum(1 for word in engagement_words if word in text_lower)
    if engagement_count >= 3:
        score += 10
    elif engagement_count >= 2:
        score += 7
    elif engagement_count >= 1:
        score += 4
    
    # Professional language indicators (0-10 points)
    professional_phrases = ['good morning', 'thank you', 'i would like', 'let me', 'i believe', 'findings', 'research']
    professional_count = sum(1 for phrase in professional_phrases if phrase in text_lower)
    if professional_count >= 2:
        score += 10
    elif professional_count >= 1:
        score += 6
    
    # Clarity indicators - avoid filler words penalty (0-5 points)
    filler_words = ['um', 'uh', 'like', 'you know', 'basically', 'actually']
    filler_count = sum(1 for filler in filler_words if filler in text_lower)
    if filler_count == 0:
        score += 5
    elif filler_count <= 2:
        score += 2
    else:
        score -= 3  # Penalty for excessive fillers
    
    return max(40, min(95, score))