from langchain_openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

llm = OpenAI(model_name="gpt-3.5-turbo", temperature=0.9)

result =llm.invoke("What is the capital of France?")

print(os.getenv("OPENAI_API_KEY"))

print(result)