try:
    import language_tool_python
    LANGUAGE_TOOL_AVAILABLE = True
    
    tool = None
except ImportError:
    print("Language Tool not available - running in demo mode")
    LANGUAGE_TOOL_AVAILABLE = False
    tool = None

def get_grammar_tool():
    global tool
    if LANGUAGE_TOOL_AVAILABLE and tool is None:
        tool = language_tool_python.LanguageTool('en-US')
    return tool

def analyze_grammar_basic(text):
    """Basic grammar analysis when LanguageTool is not available"""
    issues = []
    
    if not text or len(text.strip()) < 5:
        return []
    
    # Clean text for analysis
    text = text.strip()
    
    # Remove transcription notes
    if "[Transcribed using" in text:
        text = text.split("[Transcribed using")[0].strip()
    
    sentences = [s.strip() for s in text.split('.') if s.strip()]
    
    for i, sentence in enumerate(sentences):
        if not sentence:
            continue
            
        # Check for capitalization
        if sentence and not sentence[0].isupper():
            issues.append({
                'message': 'Sentence should start with a capital letter',
                'suggestions': [sentence[0].upper() + sentence[1:] if len(sentence) > 1 else sentence.upper()],
                'offset': i * 50,
                'length': 1
            })
        
        # Check for very long sentences (>30 words)
        words = sentence.split()
        if len(words) > 30:
            issues.append({
                'message': 'Consider breaking this long sentence into shorter ones for better clarity',
                'suggestions': ['Split into multiple sentences', 'Use connecting words like "and", "but", "however"'],
                'offset': i * 50,
                'length': len(sentence)
            })
        
        # Check for repeated words
        word_list = [w.lower().strip('.,!?;:') for w in words]
        for j, word in enumerate(word_list):
            if j > 0 and word == word_list[j-1] and len(word) > 2:
                issues.append({
                    'message': f'Repeated word "{word}" detected',
                    'suggestions': ['Remove duplicate word', 'Use a synonym'],
                    'offset': i * 50 + j * 5,
                    'length': len(word)
                })
        
        # Check for common grammar patterns
        sentence_lower = sentence.lower()
        
        # Check for "I are" instead of "I am"
        if " i are " in sentence_lower:
            issues.append({
                'message': 'Subject-verb disagreement: "I are" should be "I am"',
                'suggestions': ['I am'],
                'offset': sentence_lower.find(" i are ") + i * 50,
                'length': 5
            })
        
        # Check for "you was" instead of "you were"
        if " you was " in sentence_lower:
            issues.append({
                'message': 'Subject-verb disagreement: "you was" should be "you were"',
                'suggestions': ['you were'],
                'offset': sentence_lower.find(" you was ") + i * 50,
                'length': 7
            })
        
        # Check for missing articles
        if sentence_lower.startswith("this is ") and " presentation" in sentence_lower:
            if "this is presentation" in sentence_lower:
                issues.append({
                    'message': 'Missing article: consider "this is a presentation" or "this is the presentation"',
                    'suggestions': ['this is a presentation', 'this is the presentation'],
                    'offset': sentence_lower.find("this is presentation") + i * 50,
                    'length': 20
                })
    
    return issues[:5]  # Limit to 5 most important issues

def analyze_grammar(text):
    """Enhanced grammar analysis with fallback to basic checking"""
    if not LANGUAGE_TOOL_AVAILABLE:
        print("🔍 Using basic grammar analysis (install language-tool-python for advanced checking)")
        
        # Skip demo text analysis
        if "Demo" in text or "demo" in text or "[Demo transcription" in text:
            import random
            demo_grammar_options = [
                [],  
                [{'message': 'Consider using more varied sentence structures', 'suggestions': ['Try different sentence beginnings'], 'offset': 0, 'length': 5}],
                [{'message': 'Minor punctuation suggestion', 'suggestions': ['Add comma for clarity'], 'offset': 10, 'length': 3}]
            ]
            return random.choice(demo_grammar_options)
        
        # Use basic grammar analysis for real text
        return analyze_grammar_basic(text)
    
    try:
        if not text or len(text.strip()) < 5:
            return []
        
        # Clean text for analysis
        clean_text = text.strip()
        if "[Transcribed using" in clean_text:
            clean_text = clean_text.split("[Transcribed using")[0].strip()
        
        print(f"🔍 Analyzing grammar for {len(clean_text)} characters of text...")
        
        grammar_tool = get_grammar_tool()
        matches = grammar_tool.check(clean_text)
        corrections = []

        print(f"📊 Found {len(matches)} potential grammar issues")
        
        # Filter and prioritize important issues
        important_matches = []
        for match in matches:
            # Skip very minor issues
            if match.category in ['TYPOGRAPHY', 'WHITESPACE_RULE']:
                continue
            # Prioritize important categories
            if match.category in ['GRAMMAR', 'STYLE', 'REDUNDANCY', 'CONFUSED_WORDS']:
                important_matches.append(match)
            elif len(important_matches) < 5:  # Include others if we don't have enough
                important_matches.append(match)
        
        for match in important_matches[:8]:  # Limit to 8 most important
            corrections.append({
                'message': match.message,
                'suggestions': match.replacements[:3],  
                'offset': match.offset,
                'length': match.errorLength,
                'category': match.category
            })

        print(f"✅ Grammar analysis complete: {len(corrections)} issues to report")
        return corrections
        
    except Exception as e:
        print(f"❌ Advanced grammar check failed: {e}")
        print("🔄 Falling back to basic grammar analysis...")
        return analyze_grammar_basic(text)
