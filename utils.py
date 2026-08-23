import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from text_to_doc import get_doc_chunks
from web_crawler import crawl_site_recursively
from prompt import get_prompt
from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.messages import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("Missing API Key! Please provide a valid GEMINI_API_KEY in the .env file.")

# Configurable model (defaults to gemini-2.5-flash)
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Global variables for caching
_vector_store = None

def get_chroma_client():
    """
    Returns a Chroma vector store client (singleton).
    Uses HuggingFace embeddings for local stability.
    """
    global _vector_store
    if _vector_store is None:
        embedding_function = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        _vector_store = Chroma(
            collection_name="website_data_v5", 
            embedding_function=embedding_function,
            persist_directory="data/chroma_v5"
        )
    return _vector_store

def store_docs(url, max_pages=50):
    """
    Retrieves and processes website data recursively, storing it in a Chroma vector store.
    """
    results = crawl_site_recursively(url, max_pages=max_pages)
    if not results:
        print("⚠️ No data retrieved from website.")
        return
    
    vector_store = get_chroma_client()
    all_docs = []
    
    for text, metadata in results:
        docs = get_doc_chunks(text, metadata)
        all_docs.extend(docs)
        
    if all_docs:
        vector_store.add_documents(all_docs)
        print(f"✅ Indexed {len(results)} pages and stored {len(all_docs)} chunks.")

def make_chain(organization_name, organization_info, contact_info):
    """
    Creates a modern RAG chain using LCEL with latest Gemini models.
    """
    llm = ChatGoogleGenerativeAI(model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY, temperature=0.3)
    vector_store = get_chroma_client()
    retriever = vector_store.as_retriever(search_kwargs={"k": 7}) # Increased k for better context

    # System prompt for rephrasing
    rephrase_system_prompt = (
        "Given a chat history and the latest user question "
        "which might reference context in the chat history, "
        "formulate a standalone question which can be understood "
        "without the chat history. Do NOT answer the question, "
        "just reformulate it if needed and otherwise return it as is."
    )
    
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    
    rephrase_prompt = ChatPromptTemplate.from_messages([
        ("system", rephrase_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])
    
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, rephrase_prompt
    )
    
    # Modern QA prompt
    qa_prompt = get_prompt()

    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)
    
    return rag_chain

def get_response(question, chat_history, organization_name, organization_info, contact_info):
    """
    Generates a response using the modern RAG chain.
    """
    try:
        chain = make_chain(organization_name, organization_info, contact_info)
        
        # Convert list of tuples to HumanMessage/AIMessage objects
        formatted_history = []
        for user_msg, bot_reply in chat_history:
            formatted_history.append(HumanMessage(content=user_msg))
            formatted_history.append(AIMessage(content=bot_reply))
        
        response = chain.invoke({
            "input": question,
            "chat_history": formatted_history,
            "organization_name": organization_name,
            "organization_info": organization_info,
            "contact_info": contact_info
        })
        
        raw_answer = response.get('answer', '⚠️ No response generated.')
        if isinstance(raw_answer, list):
            # Extract string content if response block list is returned
            text_blocks = [item.get('text', '') for item in raw_answer if isinstance(item, dict) and 'text' in item]
            return "".join(text_blocks) if text_blocks else str(raw_answer)
        return raw_answer
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"❌ Error in get_response: {str(e)}"

def reset_vector_store():
    """
    Clears all stored data by deleting the persistence directory.
    """
    global _vector_store
    import shutil
    
    persist_dir = "data/chroma_v5"
    try:
        if os.path.exists(persist_dir):
            shutil.rmtree(persist_dir)
        
        # Reset the global variable to force recreation
        _vector_store = None
        return True
    except Exception as e:
        print(f"Error resetting vector store: {e}")
        return False

