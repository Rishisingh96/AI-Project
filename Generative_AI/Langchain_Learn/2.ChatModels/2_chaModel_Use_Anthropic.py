from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Initialize Anthropic model
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    temperature=0.5,
    max_tokens=100
)

# User prompt
prompt = "What is Python? Give answer in 1 sentence."

# Get AI response
response = llm.invoke(prompt)

# Beautiful terminal output
print("\n" + "=" * 60)
print("🤖 ANTHROPIC RESPONSE")
print("=" * 60)

print(f"\n🧑 You:\n{prompt}")

print(f"\n🤖 Anthropic:\n{response.content}")

print("\n" + "=" * 60)
