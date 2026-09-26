from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

import numpy as np

load_dotenv()

embedding = OpenAIEmbeddings(model='text-embedding-3-large')

documents = [
    "virat kohli is an Indian cricketer known for his aggressive batting style",
    "rohit sharma is an Indian cricketer known for his elegant batting style",
    "sourav ganguly is an Indian cricketer known for his tactical batting style",
    "ms dhoni is an Indian cricketer known for his calm batting style",
    "sachin tendulkar is an Indian cricketer known for his graceful batting style"
]

query = 'tell me about virat kohli'

doc_embeddings = embedding.embed_documents(documents)
query_embedding = embedding.embed_query(query)

# Calculate similarities
similarities = cosine_similarity([query_embedding], doc_embeddings)[0]

# Display results
print("Query:", query)
print("\nDocument Similarities:")
for i, (doc, similarity) in enumerate(zip(documents, similarities)):
    print(f"{i+1}. {doc}")
    print(f"   Similarity: {similarity:.4f}\n")

# Find most similar document
most_similar_idx = np.argmax(similarities)
print(f"Most similar document: {documents[most_similar_idx]}")
print(f"Similarity score: {similarities[most_similar_idx]:.4f}")