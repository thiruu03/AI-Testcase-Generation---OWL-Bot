from src.vectorStore import build_vectorstore
from src.generator import generate_cucumber_testcase

# Build FAISS index once
vectorstore = build_vectorstore()

def rag_generate(user_query):
    # Retrieve relevant docs
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k":3})
    docs = retriever.get_relevant_documents(user_query)

    context = "\n".join([d.page_content for d in docs])
    
    # Generate testcase
    result = generate_cucumber_testcase(context, user_query)
    return result
