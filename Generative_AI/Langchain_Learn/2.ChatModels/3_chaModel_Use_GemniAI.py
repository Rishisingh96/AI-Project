from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Initialize Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.5,
    max_output_tokens=100
)

# User prompt
prompt = "What is Python? Give answer in 1 sentence."

# Get AI response
response = llm.invoke(prompt)

# Beautiful terminal output
print("\n" + "=" * 60)
print("🤖 GEMINI AI RESPONSE")
print("=" * 60)

print(f"\n🧑 You:\n{prompt}")

print(f"\n🤖 Gemini:\n{response.content}")

print("\n" + "=" * 60)