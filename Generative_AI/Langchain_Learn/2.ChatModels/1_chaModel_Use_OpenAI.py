from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Initialize OpenAI model
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.5,
    max_tokens=100
)

# User prompt
prompt = "What is Python? Give answer in 1 sentence."

# Get AI response
response = llm.invoke(prompt)

# Beautiful terminal output
print("\n" + "=" * 60)
print("🤖 OPENAI RESPONSE")
print("=" * 60)

print(f"\n🧑 You:\n{prompt}")

print(f"\n🤖 OpenAI:\n{response.content}")

print("\n" + "=" * 60)
