import json

from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

import streamlit as st


def extract_text_from_response(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        texts = []
        for item in content:
            if isinstance(item, dict):
                if "text" in item:
                    texts.append(item["text"])
                elif "content" in item:
                    texts.append(extract_text_from_response(item["content"]))
            elif hasattr(item, "text"):
                texts.append(item.text)
        if texts:
            return "\n".join(part for part in texts if part)

    if isinstance(content, dict):
        if "text" in content:
            return str(content["text"])
        if "content" in content:
            return extract_text_from_response(content["content"])
        return json.dumps(content, ensure_ascii=False, indent=2)

    return str(content)


load_dotenv()

st.set_page_config(page_title="Gemini Summarizer", page_icon="📝")
st.title("Gemini Text Summarizer")
st.write("Paste any text below and Gemini will create a concise summary.")

user_input = st.text_area("Text to summarize", height=220)

if st.button("Summarize", type="primary"):
    if not user_input.strip():
        st.warning("Please enter some text first.")
    else:
        try:
            model = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash",
            )
            with st.spinner("Creating summary..."):
                result = model.invoke(
                    "Summarize the following text in clear bullet points. "
                    "Keep the important facts and do not add information:\n\n"
                    f"{user_input}"
                )

            summary_text = extract_text_from_response(result.content)

            st.subheader("Summary")
            if summary_text.strip().startswith("{") or summary_text.strip().startswith("["):
                try:
                    st.json(json.loads(summary_text))
                except Exception:
                    st.code(summary_text, language="json")
            else:
                st.markdown(summary_text)
        except Exception as error:
            st.error(f"Unable to create the summary: {error}")
