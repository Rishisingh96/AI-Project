from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
import re

#chat template
chat_template = ChatPromptTemplate.from_messages([
    ('system', 'You are a helpful customer support agent'),
    MessagesPlaceholder(variable_name='chat_history'),
    ('human', '{query}')
])

chat_history=[]
# load chat history - parsing the format from file in correct order
with open('chat_history.txt') as f:
    content = f.read()
    
    # Parse messages in order using a more comprehensive regex
    pattern = r'(HumanMessage|AIMessage)\(content="([^"]+)"\)'
    matches = re.findall(pattern, content)
    
    # Convert to proper message objects in order
    for msg_type, msg_content in matches:
        if msg_type == 'HumanMessage':
            chat_history.append(HumanMessage(content=msg_content))
        elif msg_type == 'AIMessage':
            chat_history.append(AIMessage(content=msg_content))

print("CHAT HISTORY:")
for i, msg in enumerate(chat_history, 1):
    role = "USER" if isinstance(msg, HumanMessage) else "AI"
    print(f"{i}. {role}: {msg.content}")

print("\n" + "=" * 50)
print("TESTING WITH DIFFERENT QUERIES")
print("=" * 50)

test_queries = [
    "Can you confirm when I'll receive my blue backpack?",
    "Do I need to pay for the return shipping?", 
    "Has my exchange been processed yet?",
    "Actually, can I get a refund instead of an exchange?",
    "Can you confirm what I ordered and what I received?"
]

for i, query in enumerate(test_queries, 1):
    print(f"\n{i}. Query: {query}")
    prompt = chat_template.invoke({'chat_history': chat_history, 'query': query})
    print(f"   - Total messages: {len(prompt.messages)}")
    print(f"   - Chat history: {len(chat_history)} messages preserved")
    print(f"   - Context: Customer order + exchange details maintained")

