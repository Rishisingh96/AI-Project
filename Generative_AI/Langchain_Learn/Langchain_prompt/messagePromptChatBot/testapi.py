import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ ERROR: GOOGLE_API_KEY not found in .env file")
    exit(1)

print(f"✅ API Key loaded: {api_key[:20]}...")

# List available models
print("\n🔍 Listing available models...")
try:
    client = genai.Client(api_key=api_key)
    models = client.models.list()
    
    print("Available models:")
    for model in models:
        if "generateContent" in model.supported_actions:
            print(f"  - {model.name}")
except Exception as e:
    print(f"❌ Could not list models: {e}")

# Test with different model names (using available models from the list)
model_names_to_try = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-flash-latest", "gemini-pro-latest"]

for model_name in model_names_to_try:
    print(f"\n🔄 Testing with model: {model_name}")
    try:
        model = ChatGoogleGenerativeAI(model=model_name)
        response = model.invoke("Hello, please respond with 'API working' if you can read this.")
        print(f"✅ SUCCESS with {model_name}!")
        print(f"📝 Response: {response.content}")
        break
    except Exception as e:
        print(f"❌ Failed with {model_name}: {str(e)[:100]}...")
