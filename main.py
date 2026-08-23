import os
import threading
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from utils import get_response, store_docs, reset_vector_store
import uvicorn

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Chatbot API", description="Modern RAG-based Chatbot")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration from .env
ORG_CONFIG = {
    "organization_name": os.getenv("ORGANIZATION_NAME", "AI Assistant"),
    "organization_info": os.getenv("ORGANIZATION_INFO", "Expert AI solution"),
    "contact_info": os.getenv("CONTACT_INFO", "support@example.com")
}

# Global status for crawling
crawl_status = {
    "is_crawling": False,
    "last_result": "",
    "current_url": ""
}

@app.get("/")
async def read_index():
    """Serve the root index page."""
    return FileResponse('index.html')

@app.post("/chat")
async def chat(request: Request):
    """
    Handle incoming chat messages and return responses from the RAG system.
    """
    data = await request.json()
    user_message = data.get("message", "").strip()
    chat_history = data.get("history", []) # Expecting a list of {user: "", bot: ""} dicts
    
    if not user_message:
        return JSONResponse(content={"reply": "⚠️ Please enter a message."}, status_code=400)

    try:
        # Convert list of history to the format LangChain expects
        formatted_history = []
        if chat_history:
            for msg in chat_history:
                formatted_history.append((msg.get('user', ''), msg.get('bot', '')))

        ai_response = get_response(
            question=user_message,
            chat_history=formatted_history,
            organization_name=ORG_CONFIG["organization_name"],
            organization_info=ORG_CONFIG["organization_info"],
            contact_info=ORG_CONFIG["contact_info"]
        )
        
        return {"reply": ai_response}
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(content={"reply": f"❌ Server Error: {str(e)}"}, status_code=500)

def run_crawl_task(url: str, max_pages: int):
    global crawl_status
    crawl_status["is_crawling"] = True
    crawl_status["current_url"] = url
    try:
        store_docs(url, max_pages=max_pages)
        crawl_status["last_result"] = f"Successfully indexed site: {url}"
    except Exception as e:
        crawl_status["last_result"] = f"Error during crawl: {str(e)}"
    finally:
        crawl_status["is_crawling"] = False

@app.post("/crawl")
async def crawl(request: Request, background_tasks: BackgroundTasks):
    """
    Endpoint to trigger crawling of a new website in background.
    """
    data = await request.json()
    url = data.get("url")
    max_pages = data.get("max_pages", 50)
    
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    
    if crawl_status["is_crawling"]:
        raise HTTPException(status_code=409, detail="A crawl is already in progress")
    
    # Start background task using FastAPI's BackgroundTasks
    background_tasks.add_task(run_crawl_task, url, max_pages)
    
    return {"message": f"Started crawling {url} in background."}

@app.get("/crawl-status")
async def get_crawl_status():
    return crawl_status

@app.post("/clear-data")
async def clear_data():
    """
    Endpoint to clear the vector database.
    """
    if crawl_status["is_crawling"]:
        raise HTTPException(status_code=409, detail="Cannot clear data while a crawl is in progress.")
    
    success = reset_vector_store()
    
    if success:
        return {"message": "Successfully cleared all knowledge base data."}
    else:
        raise HTTPException(status_code=500, detail="Failed to clear data.")

# Serve other static files
app.mount("/static", StaticFiles(directory="."), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
