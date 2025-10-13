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

def analyze_grammar(text):
    if not LANGUAGE_TOOL_AVAILABLE:
       
        if "Demo" in text or "demo" in text or "[Demo transcription" in text:
            import random
            demo_grammar_options = [
                [],  
                [{'message': 'Consider using more varied sentence structures', 'suggestions': ['Try different sentence beginnings'], 'offset': 0, 'length': 5}],
                [{'message': 'Minor punctuation suggestion', 'suggestions': ['Add comma for clarity'], 'offset': 10, 'length': 3}]
            ]
            return random.choice(demo_grammar_options)
        return []
    
    try:
        if not text or len(text.strip()) < 5:
            return []
        
        grammar_tool = get_grammar_tool()
        matches = grammar_tool.check(text)
        corrections = []

        
        for match in matches[:10]:
            corrections.append({
                'message': match.message,
                'suggestions': match.replacements[:3],  
                'offset': match.offset,
                'length': match.errorLength
            })

        return corrections
    except Exception as e:
        print(f"Grammar check failed: {e}")
        return []
