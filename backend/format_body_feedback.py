#!/usr/bin/env python3
"""
Body Language Feedback Formatter
Formats YOLO analysis results for beautiful display in the web interface
"""

def format_body_feedback_for_display(body_feedback):
    """
    Format body language feedback into structured sections for beautiful display
    """
    if not body_feedback:
        return {
            'summary': 'No body language analysis available',
            'sections': [],
            'score': 50,
            'recommendations': []
        }
    
    # Split feedback into sections
    sections = []
    current_section = None
    
    # Parse the feedback text
    lines = body_feedback.split('**')
    
    for i, line in enumerate(lines):
        if i % 2 == 1:  # Odd indices contain section headers
            current_section = {
                'title': line.strip(':'),
                'content': '',
                'icon': get_section_icon(line)
            }
        elif i % 2 == 0 and current_section:  # Even indices contain content
            current_section['content'] = line.strip()
            if current_section['content']:
                sections.append(current_section)
            current_section = None
    
    # Extract key metrics
    summary = extract_summary(body_feedback)
    score = extract_score(body_feedback)
    recommendations = extract_recommendations(body_feedback)
    
    return {
        'summary': summary,
        'sections': sections,
        'score': score,
        'recommendations': recommendations,
        'technical_details': extract_technical_details(body_feedback)
    }

def get_section_icon(section_title):
    """Get appropriate icon for each section"""
    icons = {
        'YOLO Detection': '🎯',
        'YOLO Performance': '📊',
        'Head/Face': '😊',
        'Arms/Gestures': '👋',
        'Posture/Stance': '🧍',
        'Overall Coordination': '🎭',
        'Movement Balance': '⚖️',
        'Engagement Indicators': '✅',
        'Gesture Variety': '👐',
        'Dynamic Presence': '🔄',
        'Analysis Method': '🚀'
    }
    
    for key, icon in icons.items():
        if key.lower() in section_title.lower():
            return icon
    
    return '📋'

def extract_summary(feedback):
    """Extract a concise summary from the feedback"""
    if 'Outstanding' in feedback or 'Exceptional' in feedback:
        return 'Outstanding body language with exceptional presence and coordination!'
    elif 'Excellent' in feedback and 'masterful' in feedback.lower():
        return 'Excellent body language with strong coordination across all regions.'
    elif 'Good' in feedback and 'coordination' in feedback.lower():
        return 'Good body language foundation with room for enhanced coordination.'
    elif 'Moderate' in feedback or 'developing' in feedback.lower():
        return 'Developing body language skills with specific areas for improvement.'
    else:
        return 'Body language analysis completed with actionable recommendations.'

def extract_score(feedback):
    """Extract strict body language score - must match comprehensive_feedback.py exactly"""
    if not feedback:
        return 45
    
    feedback_lower = feedback.lower()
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

def extract_recommendations(feedback):
    """Extract actionable recommendations"""
    recommendations = []
    
    if 'nod frequently' in feedback.lower():
        recommendations.append('Practice frequent head nods to show engagement')
    if 'hand gestures' in feedback.lower() and ('try' in feedback.lower() or 'practice' in feedback.lower()):
        recommendations.append('Develop more expressive hand gestures')
    if 'weight shift' in feedback.lower():
        recommendations.append('Use purposeful weight shifts and stance changes')
    if 'eye contact' in feedback.lower():
        recommendations.append('Maintain dynamic eye contact patterns')
    if 'facial expressions' in feedback.lower() and 'more' in feedback.lower():
        recommendations.append('Enhance facial expressiveness and animation')
    if 'coordination' in feedback.lower() and ('work' in feedback.lower() or 'practice' in feedback.lower()):
        recommendations.append('Practice coordinating movements across body regions')
    
    # Add general recommendations based on feedback tone
    if 'static' in feedback.lower() or 'rigid' in feedback.lower():
        recommendations.append('Focus on natural, flowing movements')
    if 'limited' in feedback.lower():
        recommendations.append('Expand your range of expressive movements')
    
    return recommendations[:5]  # Limit to top 5 recommendations

def extract_technical_details(feedback):
    """Extract technical analysis details"""
    details = {}
    
    # Extract confidence percentage
    import re
    confidence_match = re.search(r'confidence:\s*(\d+\.?\d*)%', feedback)
    if confidence_match:
        details['confidence'] = float(confidence_match.group(1))
    
    # Extract detection rate
    detection_match = re.search(r'(\d+)%\s*frame', feedback)
    if detection_match:
        details['detection_rate'] = int(detection_match.group(1))
    
    # Extract analysis method
    if 'YOLO v8' in feedback:
        details['method'] = 'YOLO v8 Pose Detection'
        details['keypoints'] = 17
        details['precision'] = 'Pixel-level'
    
    return details

def create_detailed_body_section_html(formatted_feedback):
    """Create HTML for detailed body language section"""
    html = f"""
    <div class="body-analysis-detailed">
        <div class="analysis-summary">
            <h3>📊 Analysis Summary</h3>
            <p class="summary-text">{formatted_feedback['summary']}</p>
            <div class="score-badge">Score: {formatted_feedback['score']}/100</div>
        </div>
        
        <div class="analysis-sections">
    """
    
    for section in formatted_feedback['sections']:
        html += f"""
            <div class="analysis-section">
                <div class="section-header">
                    <span class="section-icon">{section['icon']}</span>
                    <span class="section-title">{section['title']}</span>
                </div>
                <div class="section-content">{section['content']}</div>
            </div>
        """
    
    if formatted_feedback['recommendations']:
        html += """
            <div class="recommendations-section">
                <h4>🎯 Key Recommendations</h4>
                <ul class="recommendations-list">
        """
        for rec in formatted_feedback['recommendations']:
            html += f"<li>{rec}</li>"
        
        html += """
                </ul>
            </div>
        """
    
    if formatted_feedback['technical_details']:
        details = formatted_feedback['technical_details']
        html += f"""
            <div class="technical-details">
                <h4>🔬 Technical Analysis</h4>
                <div class="tech-stats">
        """
        if 'confidence' in details:
            html += f"<span class='tech-stat'>Confidence: {details['confidence']:.1f}%</span>"
        if 'detection_rate' in details:
            html += f"<span class='tech-stat'>Detection: {details['detection_rate']}%</span>"
        if 'method' in details:
            html += f"<span class='tech-stat'>Method: {details['method']}</span>"
        
        html += """
                </div>
            </div>
        """
    
    html += """
        </div>
    </div>
    """
    
    return html