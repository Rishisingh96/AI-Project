import os

# Hugging Face model/cache yahan save hoga
os.environ["HF_HOME"] = r"F:\AI Project\Generative_AI\Langchain_Learn\huggingface_cache"

from langchain_huggingface import (
    ChatHuggingFace,
    HuggingFacePipeline
)

llm = HuggingFacePipeline.from_model_id(
    model_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",
    pipeline_kwargs={
        "max_new_tokens": 100,
        "temperature": 0.5,
        "do_sample": True
    }
)

model = ChatHuggingFace(llm=llm)

prompt = "What is the capital of India? Give answer in one sentence."

response = model.invoke(prompt)

print(response.content)