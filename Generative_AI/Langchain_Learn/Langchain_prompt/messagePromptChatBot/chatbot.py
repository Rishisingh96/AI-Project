import json
import os

from dotenv import load_dotenv

from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from langchain_google_genai import ChatGoogleGenerativeAI


# -------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# -------------------------------------------

load_dotenv()


# -------------------------------------------
# 2. CONFIGURATION
# -------------------------------------------

HISTORY_FILE = "chat_history.json"

model = ChatGoogleGenerativeAI(
    model="gemini-flash-latest"
)


# -------------------------------------------
# 3. CHAT PROMPT
# -------------------------------------------

chat_template = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a helpful assistant.

        Use the previous conversation history when
        answering follow-up questions.

        If the user asks about something they told
        you earlier, use the chat history.

        If the information does not exist in the
        conversation history, say that you do not know.
        """
    ),

    MessagesPlaceholder(
        variable_name="chat_history"
    ),

    (
        "human",
        "{query}"
    )
])


# -------------------------------------------
# 4. LOAD CHAT HISTORY FROM JSON
# -------------------------------------------

def load_chat_history():

    if not os.path.exists(HISTORY_FILE):
        return []

    try:

        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

    except (json.JSONDecodeError, FileNotFoundError):

        return []


    chat_history = []

    for message in data:

        if message["role"] == "human":

            chat_history.append(
                HumanMessage(
                    content=message["content"]
                )
            )

        elif message["role"] == "ai":

            chat_history.append(
                AIMessage(
                    content=message["content"]
                )
            )

    return chat_history


# -------------------------------------------
# 5. SAVE CHAT HISTORY TO JSON
# -------------------------------------------

def save_chat_history(chat_history):

    data = []

    for message in chat_history:

        if isinstance(message, HumanMessage):

            data.append({
                "role": "human",
                "content": message.content
            })

        elif isinstance(message, AIMessage):

            data.append({
                "role": "ai",
                "content": message.content
            })


    with open(
        HISTORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


# -------------------------------------------
# 6. LOAD PREVIOUS CONVERSATION
# -------------------------------------------

chat_history = load_chat_history()

print("=" * 50)
print("CHATBOT STARTED")
print("=" * 50)

print(
    f"Loaded {len(chat_history)} previous messages."
)

print("Type 'exit' to stop the chatbot.")
print()


# -------------------------------------------
# 7. CHAT LOOP
# -------------------------------------------

while True:

    query = input("You: ").strip()


    # Exit chatbot
    if query.lower() == "exit":

        print("AI: Goodbye!")

        break


    # ---------------------------------------
    # CREATE PROMPT
    # ---------------------------------------

    prompt = chat_template.invoke({

        "chat_history": chat_history,

        "query": query

    })


    # ---------------------------------------
    # SEND PROMPT TO MODEL
    # ---------------------------------------

    response = model.invoke(
        prompt.messages
    )

    # Handle response format
    if isinstance(response.content, list) and len(response.content) > 0:
        if isinstance(response.content[0], dict) and 'text' in response.content[0]:
            ai_response = response.content[0]['text']
        else:
            ai_response = str(response.content)
    else:
        ai_response = response.content

    print(f"AI: {ai_response}")


    # ---------------------------------------
    # ADD NEW CONVERSATION TO MEMORY
    # ---------------------------------------

    chat_history.append(
        HumanMessage(
            content=query
        )
    )

    chat_history.append(
        AIMessage(
            content=ai_response
        )
    )


    # ---------------------------------------
    # SAVE UPDATED HISTORY
    # ---------------------------------------

    save_chat_history(chat_history)