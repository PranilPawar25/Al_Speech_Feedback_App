def generate_overall_feedback(transcription, grammar_feedback, body_feedback):
    """
    Generate comprehensive feedback combining speech, grammar, and body language analysis
    """
    feedback_sections = []
    
 
    word_count = len(transcription.split()) if transcription else 0
    
    if word_count == 0:
        speech_clarity = "❌ No clear speech detected. Ensure you're speaking clearly and the audio quality is good."
    elif word_count < 10:
        speech_clarity = "⚠️ Very brief speech detected. Consider speaking for longer to get better feedback."
    elif word_count < 50:
        speech_clarity = "📝 Short speech segment analyzed. Your speech was clear enough for transcription."
    else:
        speech_clarity = "✅ Good speech length and clarity detected."
    
    feedback_sections.append(f"**Speech Clarity:** {speech_clarity}")
    

    if isinstance(grammar_feedback, list):
        if len(grammar_feedback) == 0:
            grammar_summary = "✅ Excellent grammar - no issues detected!"
        elif len(grammar_feedback) <= 2:
            grammar_summary = f"⚠️ Minor grammar issues found ({len(grammar_feedback)} issues). Review the suggestions above."
        else:
            grammar_summary = f"❌ Several grammar issues detected ({len(grammar_feedback)} issues). Focus on proofreading your speech."
    else:
        grammar_summary = "Could not analyze grammar."
    
    feedback_sections.append(f"**Grammar:** {grammar_summary}")
    

    if "excellent" in body_feedback.lower() or "great" in body_feedback.lower():
        body_summary = "✅ Strong body language overall."
    elif "good" in body_feedback.lower() or "decent" in body_feedback.lower():
        body_summary = "👍 Good body language with room for improvement."
    else:
        body_summary = "📈 Focus on improving your body language and presence."
    
    feedback_sections.append(f"**Body Language:** {body_summary}")
    

    score_components = []
    
 
    if word_count >= 50:
        speech_score = 40
    elif word_count >= 20:
        speech_score = 30
    elif word_count >= 10:
        speech_score = 20
    else:
        speech_score = 10
    score_components.append(speech_score)
    

    if isinstance(grammar_feedback, list):
        if len(grammar_feedback) == 0:
            grammar_score = 30
        elif len(grammar_feedback) <= 2:
            grammar_score = 20
        else:
            grammar_score = 10
    else:
        grammar_score = 15
    score_components.append(grammar_score)
    

    if "excellent" in body_feedback.lower() or "great" in body_feedback.lower():
        body_score = 30
    elif "good" in body_feedback.lower():
        body_score = 20
    else:
        body_score = 15
    score_components.append(body_score)
    
    total_score = sum(score_components)
    

    if total_score >= 85:
        overall = "🌟 **Excellent Performance!** You demonstrated strong speaking skills across all areas."
    elif total_score >= 70:
        overall = "👍 **Good Performance!** You're doing well with some areas for improvement."
    elif total_score >= 50:
        overall = "📈 **Developing Skills.** Focus on the specific feedback to improve your speaking."
    else:
        overall = "💪 **Keep Practicing!** There's significant room for improvement in multiple areas."

    recommendations = []
    if word_count < 30:
        recommendations.append("Practice speaking for longer periods")
    if isinstance(grammar_feedback, list) and len(grammar_feedback) > 2:
        recommendations.append("Review grammar rules and practice proofreading")
    if "work on" in body_feedback.lower() or "focus on" in body_feedback.lower():
        recommendations.append("Practice in front of a mirror to improve body language")
    
    if recommendations:
        rec_text = "**Key Recommendations:** " + ", ".join(recommendations)
        feedback_sections.append(rec_text)
    
    return {
        'overall_assessment': overall,
        'score': f"{total_score}/100",
        'detailed_feedback': feedback_sections
    }