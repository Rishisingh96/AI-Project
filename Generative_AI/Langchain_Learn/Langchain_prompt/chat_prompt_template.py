from langchain_core.prompts import ChatPromptTemplate

chat_template = ChatPromptTemplate.from_messages([
    ('system', 'You are a helpfull {domain} expert'),
    ('human', 'Explain in simple terms , what is {topic}')
])

prompt = chat_template.invoke({'domain':'cricket', 'topic':'Dusra'})

print(prompt)