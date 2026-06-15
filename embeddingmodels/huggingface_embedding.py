from langchain_huggingface import HuggingFaceEmbeddings
embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
text=[
    "Hello! This is my first GenAI Embedding Model.",
    "it is going to be helpful for me."
]
vector=embedding.embed_documents(text)
print(vector)