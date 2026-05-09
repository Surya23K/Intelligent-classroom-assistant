import os
import google.generativeai as genai

def test_translation_logic(api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    # Test Language Detection & Transcription Prompt
    print("Testing Language Detection Prompt...")
    detect_prompt = """
    Analyze a hypothetical audio file (simulated here) and provide:
    1. A full, accurate transcript of everything said.
    2. A concise summary of the lecture in bullet points.
    3. A list of key keywords (comma-separated).
    4. Detect the original language of the audio (e.g., 'English', 'Malayalam', 'Hindi').
    
    Format your response exactly as:
    TRANSCRIPT:
    [Full transcript here]
    SUMMARY:
    [Summary here]
    KEYWORDS:
    [Keyword 1, Keyword 2, ...]
    ORIGINAL_LANGUAGE:
    [Language Name]
    
    Simulate for a 1-sentence English lecture: 'Welcome to our class on AI.'
    """
    
    response = model.generate_content(detect_prompt)
    print("Detection Response:")
    print(response.text)
    
    # Test Translation Prompt
    print("\nTesting Translation Prompt...")
    translate_prompt = """
    Translate the following lecture content from English to Malayalam.
    
    TRANSCRIPT:
    Welcome to our class on AI.
    
    SUMMARY:
    - Introduction to AI classroom.
    
    KEYWORDS:
    AI, Class, Education
    
    Provide the translated content in the same format:
    TRANSCRIPT:
    [Translated transcript]
    SUMMARY:
    [Translated summary]
    KEYWORDS:
    [Translated keywords]
    """
    
    response = model.generate_content(translate_prompt)
    print("Translation Response:")
    print(response.text)

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        test_translation_logic(api_key)
    else:
        print("GEMINI_API_KEY not found in environment.")
