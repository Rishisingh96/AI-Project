from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.7
)

# -----------------------------------
# Store complete conversation history
# -----------------------------------
chat_history = []

print("Chatbot started. Type 'exit' or 'quit' to stop.\n")


while True:

    user_input = input("You: ")

    # Exit chatbot
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chatbot. Goodbye!")
        break


    # -----------------------------------
    # 1. Add NEW user message to history
    # -----------------------------------
    chat_history.append(
        HumanMessage(content=user_input)
    )


    # -----------------------------------
    # 2. Send PREVIOUS + NEW history
    #    to Gemini
    # -----------------------------------
    response = model.invoke(chat_history)


    # -----------------------------------
    # 3. Add NEW AI response to history
    # -----------------------------------
    chat_history.append(response)


    # -----------------------------------
    # 4. Show current AI response
    # -----------------------------------
    print(f"Bot: {response.text}")


    # -----------------------------------
    # 5. Show COMPLETE chat history
    # -----------------------------------
    print("\n--------- CHAT HISTORY ---------")

    for message in chat_history:

        if isinstance(message, HumanMessage):
            print(f"You: {message.content}")

        else:
            print(f"Bot: {message.text}")

    print("--------------------------------\n")







# from langchain_google_genai import ChatGoogleGenerativeAI
# from dotenv import load_dotenv

# # Load environment variables from .env file
# load_dotenv()

# # Create Gemini model
# model = ChatGoogleGenerativeAI(
#     model="gemini-3.5-flash",
#     temperature=0.7
# )

# print("Chatbot started. Type 'exit' or 'quit' to stop.\n")

# chatbot_history = []  # Initialize an empty list to store the conversation history

# while True:
#     user_input = input("You: ")

#     chatbot_history.append(user_input)  # Add user input to history

#     if user_input=='exit':
#         print("Exiting the chatbot. Goodbye!")
#         break

#     response = model.invoke(chatbot_history)  # Pass the entire conversation history to the model)

#     chatbot_history.append(response.content)  # Add model response to history

#     print(f"Bot: {response.content}")

#     print("chatbot_history:", chatbot_history)  # Print the conversation history for debugging
