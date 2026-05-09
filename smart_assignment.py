import streamlit as st
import PyPDF2
from docx import Document
import os
import random

# Function to extract text from PDF
def extract_text_from_pdf(file):
    try:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return ""

# Function to extract text from DOCX
def extract_text_from_docx(file):
    try:
        doc = Document(file)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        st.error(f"Error reading DOCX: {e}")
        return ""

# Basic Keyword-Based Question Generator (Fallback)
def generate_questions_keyword_heuristic(text, num_mcq, marks_mcq, num_short, marks_short, num_long, marks_long, difficulty, level):
    # Clean and extract significant sentences
    sentences = [s.strip() for s in text.replace('\n', ' ').split('.') if len(s.strip()) > 30]
    random.shuffle(sentences)
    
    all_questions = {"MCQ": [], "Short Answer": [], "Long Answer": []}
    
    # Question stems for variety
    stems = {
        "Short Answer": [
            "Briefly explain the significance of:",
            "What is the primary role of:",
            "Define the concept of:",
            "In your own words, describe:",
            "Summarize the key point regarding:"
        ],
        "Long Answer": [
            "Critically analyze the following concept in depth:",
            "Discuss the implications and broader context of:",
            "Evaluate the effectiveness and significance of:",
            "Compare and contrast the ideas surrounding:",
            "Provide a comprehensive overview of the following topic mentioned in the text:"
        ]
    }
    
    sentence_idx = 0
    
    # helper to fetch next sentence
    def get_sentence():
        nonlocal sentence_idx
        if not sentences:
            return "the core subject matter"
        s = sentences[sentence_idx % len(sentences)]
        sentence_idx += 1
        return s

    # Generate MCQs (Part A)
    for i in range(num_mcq):
        seed_sentence = get_sentence()
        words = seed_sentence.split()
        snippet = " ".join(words[:7]) if len(words) > 7 else seed_sentence
        
        distractors = []
        if len(sentences) > 4:
            other_indices = [(sentence_idx + j) % len(sentences) for j in range(1, 4)]
            for idx in other_indices:
                d_sentence = sentences[idx]
                d_words = d_sentence.split()
                distractors.append(" ".join(d_words[:7]) if len(d_words) > 7 else d_sentence)
        else:
            distractors = ["Alternative context A", "Alternative context B", "Alternative context C"]
        
        options = [snippet] + distractors
        random.shuffle(options)
        correct_index = options.index(snippet)
        correct_letter = chr(65 + correct_index) 

        q_text = f"Q{i+1}. Which of the following best reflects the discussion in the text regarding '{snippet}'?\n"
        for j, opt in enumerate(options):
            q_text += f"   {chr(65+j)}) {opt}\n"
        q_text += f"\n   **Correct Answer: {correct_letter}**"
        all_questions["MCQ"].append(q_text)

    # Generate Short Answer (Part B)
    for i in range(num_short):
        seed_sentence = get_sentence()
        words = seed_sentence.split()
        snippet = " ".join(words[:7]) if len(words) > 7 else seed_sentence
        stem = random.choice(stems["Short Answer"])
        q_text = f"Q{i+1+num_mcq}. {stem} '{snippet}'"
        all_questions["Short Answer"].append(q_text)

    # Generate Long Answer (Part C)
    for i in range(num_long):
        seed_sentence = get_sentence()
        words = seed_sentence.split()
        snippet = " ".join(words[:7]) if len(words) > 7 else seed_sentence
        stem = random.choice(stems["Long Answer"])
        q_text = f"Q{i+1+num_mcq+num_short}. {stem} '{snippet}'"
        all_questions["Long Answer"].append(q_text)
        
    return all_questions

# OpenAI Question Generator
def generate_questions_openai(text, counts_marks, api_key, difficulty, level):
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        You are an expert educator. Create an assignment based on the text provided below.
        
        Configuration:
        - Target Education Level: {level}
        - Difficulty Level: {difficulty}
        
        Required Questions:
        - MCQ: {counts_marks['num_mcq']} questions
        - Short Answer: {counts_marks['num_short']} questions
        - Long Answer: {counts_marks['num_long']} questions
        
        Requirements:
        - The questions must be highly relevant to the provided text.
        - Ensure the tone and complexity match the {level} level and {difficulty} difficulty.
        - Format the output as follows:
          [PART A]
          (List MCQ questions with 4 options and correct answer)
          [PART B]
          (List Short Answer questions)
          [PART C]
          (List Long Answer questions)
          
        - Do NOT include labels like [MCQ] or [Short Answer] within the questions themselves.
        - Use numbered lists like 1, 2, 3... starting from 1 for each PART.
        
        Text Content:
        {text[:4000]} 
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a helpful assistant that generates educational assignments for {level} level students."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2500,
            temperature=0.7
        )
        
        # Simple parsing logic (might need adjustment depending on AI output)
        content = response.choices[0].message.content
        parts = {"MCQ": [], "Short Answer": [], "Long Answer": []}
        
        current_part = None
        for line in content.split('\n'):
            line = line.strip()
            if "[PART A]" in line:
                current_part = "MCQ"
            elif "[PART B]" in line:
                current_part = "Short Answer"
            elif "[PART C]" in line:
                current_part = "Long Answer"
            elif line and current_part:
                parts[current_part].append(line)
        
        return parts
        
    except Exception as e:
        st.error(f"OpenAI API Error: {e}")
        return {"MCQ": [], "Short Answer": [], "Long Answer": []}

# --- Streamlit UI ---

st.set_page_config(page_title="Smart Assignment Generator", page_icon="📝")

st.title("📝 Smart Assignment Generator")
st.write("Upload syllabus/study material or paste text to generate assignments automatically.")

# Sidebar for Settings
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("OpenAI API Key (Optional)", type="password")
    if not api_key:
        st.info("No API Key? Using basic heuristic generator.")
    
    st.divider()
    
    st.markdown("---")
    st.markdown("### 1. MCQ Questions")
    num_mcq = st.number_input("Number of MCQs", min_value=0, max_value=20, value=5, key="mcq_cnt")
    marks_mcq = st.number_input("Marks per Question (MCQ)", min_value=1, max_value=100, value=2, key="mcq_mrks")
        
    st.markdown("### 2. Short Answer")
    num_short = st.number_input("Number of Short Questions", min_value=0, max_value=20, value=5, key="short_cnt")
    marks_short = st.number_input("Marks per Question (Short)", min_value=1, max_value=100, value=5, key="short_mrks")
        
    st.markdown("### 3. Long Answer")
    num_long = st.number_input("Number of Long Questions", min_value=0, max_value=20, value=2, key="long_cnt")
    marks_long = st.number_input("Marks per Question (Long)", min_value=1, max_value=100, value=10, key="long_mrks")

    total_marks = (num_mcq * marks_mcq) + (num_short * marks_short) + (num_long * marks_long)
    st.info(f"**Total Marks: {total_marks}**")
    
    st.divider()
    
    difficulty = st.select_slider("Difficulty Level", options=["Easy", "Medium", "Difficult"], value="Medium")
    edu_level = st.selectbox("Education Level", ["School", "Undergraduate (UG)", "Postgraduate (PG)"])

    st.divider()
    
    st.subheader("⏰ Submission Details")
    deadline_date = st.date_input("Deadline Date")
    deadline_time = st.time_input("Deadline Time")

# Main Input Section
tab1, tab2 = st.tabs(["📂 Upload File", "✍️ Paste Text"])

content_text = ""

with tab1:
    uploaded_file = st.file_uploader("Upload Syllabus/Material", type=['pdf', 'docx', 'txt'])
    if uploaded_file is not None:
        file_ext = os.path.splitext(uploaded_file.name)[1].lower()
        
        if file_ext == ".pdf":
            content_text = extract_text_from_pdf(uploaded_file)
        elif file_ext == ".docx":
            content_text = extract_text_from_docx(uploaded_file)
        elif file_ext == ".txt":
            content_text = str(uploaded_file.read(), "utf-8")
            
        if content_text:
            st.success(f"File '{uploaded_file.name}' loaded successfully!")
            with st.expander("View Extracted Text"):
                st.text(content_text[:1000] + "..." if len(content_text) > 1000 else content_text)

with tab2:
    text_input = st.text_area("Paste text here", height=200)
    if text_input:
        content_text = text_input

# Generation Section
if st.button("Generate Assignment", type="primary"):
    if not content_text.strip():
        st.warning("Please upload a file or paste text content first.")
    else:
        with st.spinner("Generating questions..."):
            counts_marks = {
                "num_mcq": num_mcq, "marks_mcq": marks_mcq,
                "num_short": num_short, "marks_short": marks_short,
                "num_long": num_long, "marks_long": marks_long
            }
            
            if api_key:
                all_questions = generate_questions_openai(
                    content_text, counts_marks, api_key, difficulty, edu_level
                )
                method = "AI Generation"
            else:
                all_questions = generate_questions_keyword_heuristic(
                    content_text, num_mcq, marks_mcq, num_short, marks_short, num_long, marks_long,
                    difficulty, edu_level
                )
                method = "Heuristic Generation (No API Key)"
            
            st.divider()
            st.subheader(f"📄 Generated Assignment ({method})")
            
            # Assignment Header Info
            st.markdown(f"**Education Level:** {edu_level}")
            st.markdown(f"**Difficulty:** {difficulty}")
            st.markdown(f"**Submission Deadline:** {deadline_date.strftime('%Y-%m-%d')} {deadline_time.strftime('%H:%M')}")
            
            total_calc = (num_mcq * marks_mcq) + (num_short * marks_short) + (num_long * marks_long)
            st.markdown(f"**Total Marks:** {total_calc}")
            st.divider()
            
            assignment_text = (
                f"{' ' * 20}Assignment - {edu_level} Level\n"
                f"Difficulty: {difficulty} {' ' * 30} Total Marks: {total_calc}\n"
                f"Deadline: {deadline_date.strftime('%Y-%m-%d')} {deadline_time.strftime('%H:%M')}\n"
                f"{'-' * 80}\n\n"
            )
            
            sections = [
                ("PART A", f"({marks_mcq} Marks Each)", all_questions.get("MCQ", []), marks_mcq),
                ("PART B", f"({marks_short} Marks Each)", all_questions.get("Short Answer", []), marks_short),
                ("PART C", f"({marks_long} Marks Each)", all_questions.get("Long Answer", []), marks_long)
            ]
            
            for title, subtitle, qs, m in sections:
                if qs:
                    header = f"### {title} {subtitle}"
                    st.markdown(header)
                    assignment_text += f"{title} {subtitle}\n\n"
                    
                    for q in qs:
                        if q.strip():
                            # Simple logic to align marks on the right for TXT/Markdown
                            # Using a flex-like display for Streamlit list items or just clean markdown
                            line_content = q.strip()
                            # Show marks on the right in streamlit
                            st.write(f"{line_content}")
                            st.markdown(f"<div style='text-align: right; font-weight: bold;'>[{m} Marks]</div>", unsafe_allow_html=True)
                            
                            assignment_text += f"{line_content}\n"
                            assignment_text += f"{' ' * 60}[{m} Marks]\n\n"
                    
                    st.divider()
                    assignment_text += f"{'-' * 40}\n"
            
            st.download_button(
                label="📥 Download Assignment as TXT",
                data=assignment_text,
                file_name=f"assignment_{edu_level.replace(' ', '_')}.txt",
                mime="text/plain"
            )
