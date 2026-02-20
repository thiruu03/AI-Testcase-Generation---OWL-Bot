from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import CharacterTextSplitter
from langchain.docstore.document import Document
import os

def build_vectorstore(data_path="src/data/guidewire_policies/"):
    embeddings = HuggingFaceEmbeddings()
    docs = []

    # Read all files in data folder
    for file in os.listdir(data_path):
        if file.endswith(".txt") or file.endswith(".md"):
            with open(os.path.join(data_path, file), "r", encoding="utf-8") as f:
                content = f.read()
                docs.append(Document(page_content=content, metadata={"source": file}))

    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = splitter.split_documents(docs)

    vectorstore = FAISS.from_documents(split_docs, embeddings)
    return vectorstore
