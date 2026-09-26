from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from dotenv import load_dotenv

load_dotenv()

llm = HuggingFaceEndpoint(
    repo_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",

    provider="featherless-ai",

    max_new_tokens=100,
    temperature=0.5
)

model = ChatHuggingFace(llm=llm)

prompt = "What is Python? Give answer in 1 sentence."

response = model.invoke(prompt)

print("\n" + "=" * 60)
print("🤗 HUGGING FACE API RESPONSE")
print("=" * 60)

print(f"\n🧑 You:\n{prompt}")
print(f"\n🤖 TinyLlama:\n{response.content}")

print("\n" + "=" * 60)