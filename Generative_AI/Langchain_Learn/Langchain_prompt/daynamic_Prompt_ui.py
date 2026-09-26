from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash"
)

st.header("Research Tool")

paper_input = st.selectbox(
    "Select Research Paper Name",
    [
        "Attention Is All You Need",
        "BERT: Pre-training of Deep Bidirectional Transformers",
        "GPT-3: Language Models are Few-Shot Learners",
        "Diffusion Models Beat GANs on Image Synthesis"
    ]
)

style_input = st.selectbox(
    "Select Explanation Style",
    [
        "Beginner-Friendly",
        "Technical",
        "Code-Oriented",
        "Mathematical"
    ]
)

length_input = st.selectbox(
    "Select Explanation Length",
    [
        "Short (1-2 paragraphs)",
        "Medium (3-5 paragraphs)",
        "Long (detailed explanation)"
    ]
)

if st.button("Summarize"):

    prompt = f"""
    Explain the research paper "{paper_input}".

    Explanation style:
    {style_input}

    Explanation length:
    {length_input}

    Explain the paper clearly and include:
    1. Main objective
    2. Core idea
    3. Architecture or methodology
    4. Important concepts
    5. Advantages
    6. Limitations
    7. Final conclusion
    """

    response = model.invoke(prompt)

    st.write(response.text)