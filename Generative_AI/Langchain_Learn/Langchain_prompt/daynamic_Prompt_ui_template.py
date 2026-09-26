from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from prompt_template import template

import streamlit as st


# Load environment variables
load_dotenv()


# Gemini Model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash"
)


# Page heading
st.header("Research Tool")


# Research paper selection
paper_input = st.selectbox(
    "Select Research Paper Name",
    [
        "Attention Is All You Need",
        "BERT: Pre-training of Deep Bidirectional Transformers",
        "GPT-3: Language Models are Few-Shot Learners",
        "Diffusion Models Beat GANs on Image Synthesis"
    ]
)


# Explanation style
style_input = st.selectbox(
    "Select Explanation Style",
    [
        "Beginner-Friendly",
        "Technical",
        "Code-Oriented",
        "Mathematical"
    ]
)


# Explanation length
length_input = st.selectbox(
    "Select Explanation Length",
    [
        "Short (1-2 paragraphs)",
        "Medium (3-5 paragraphs)",
        "Long (detailed explanation)"
    ]
)


# Button
if st.button("Summarize"):

    # Fill the placeholders
    prompt = template.invoke(
        {
            "paper_input": paper_input,
            "style_input": style_input,
            "length_input": length_input
        }
    )

    # Send prompt to Gemini
    result = model.invoke(prompt)

    # Display Gemini response
    st.write(result.content)