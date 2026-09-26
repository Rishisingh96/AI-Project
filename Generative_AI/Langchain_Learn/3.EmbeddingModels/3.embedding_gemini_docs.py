from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

embedding = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

document = [
    "Delhi is tha capital of India",
    "Kolkata is the capital of west Bangal", 
]

result = embedding.embed_documents(document)

print(str(result))