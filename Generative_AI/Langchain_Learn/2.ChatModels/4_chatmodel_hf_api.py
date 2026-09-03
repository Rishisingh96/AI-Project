from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Hugging Face model endpoint
llm = HuggingFaceEndpoint(
    repo_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",
    max_new_tokens=100
)

# Convert LLM into Chat Model
chat_model = ChatHuggingFace(llm=llm)

# User prompt
prompt = "What is Python? Give answer in 1 sentence."

# Get AI response
response = chat_model.invoke(prompt)

# Clean terminal output
print("\n" + "=" * 60)
print("🤗 HUGGING FACE AI RESPONSE")
print("=" * 60)

print(f"\n🧑 You:\n{prompt}")

print(f"\n🤖 TinyLlama:\n{response.content}")

print("\n" + "=" * 60)