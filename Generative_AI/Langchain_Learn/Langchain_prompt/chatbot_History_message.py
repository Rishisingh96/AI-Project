from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from dotenv import load_dotenv


load_dotenv()


model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.7
)


chat_history = []


while True:

    user_input = input("You: ")


    # Add user message into chat history
    chat_history.append(
        HumanMessage(content=user_input)
    )


    # Exit chatbot
    if user_input.lower() == "exit":
        break


    # Send complete history to Gemini
    result = model.invoke(chat_history)


    # Add AI response into chat history
    chat_history.append(
        AIMessage(content=result.text)
    )


    # Show current AI response
    print("AI:", result.text)


# Show complete chat history
print(chat_history)