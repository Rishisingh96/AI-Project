from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.7
)

print("Chatbot started. Type 'exit' or 'quit' to stop.\n")

while True:
    user_input = input("You: ")

    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chatbot. Goodbye!")
        break

    response = model.invoke(user_input)

    print(f"Bot: {response.text}")



# OpenAI API Key is required to run this code. Make sure to set the OPENAI_API_KEY environment variable before running the script.
# from  langchain_openai import ChatOpenAI
# form dotenv import load_dotenv

# load_dotenv()   

# model = ChatOpenAI()

# while True:
#     user_input = input("You: ")
#     if user_input.lower() in ["exit", "quit"]:
#         print("Exiting the chatbot. Goodbye!")
#         break

#     response = model.predict(user_input)
#     print(f"Bot: {response}")

