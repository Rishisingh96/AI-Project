from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash"
)

prompt = """
Explain the Attention Is All You Need research paper
in beginner-friendly language.

Explain:
1. Main idea
2. Transformer architecture
3. Self-attention
4. Advantages
5. Conclusion
"""

response = model.invoke(prompt)

print(response.text)