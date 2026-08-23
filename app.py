import os
import threading
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from utils import get_response, store_docs, reset_vector_store

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app) # Enable CORS for frontend interaction

# Default Organization Configuration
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

@app.route("/")
def index():
    """Serve the root index page."""
    return send_from_directory('.', 'chatboxindex.html')

@app.route("/admin")
def admin():
    """Serve the admin/crawling page."""
    return send_from_directory('.', 'admin.html')

@app.route("/<path:path>")
def serve_static(path):
    """Serve other static files like CSS and JS."""
    return send_from_directory('.', path)

@app.route("/chat", methods=["POST"])
def chat():
    """
    Handle incoming chat messages and return responses from the RAG system.
    """
    data = request.json
    user_message = data.get("message", "").strip()
    chat_history = data.get("history", []) # Expecting a list of (human, ai) tuples
    
    if not user_message:
        return jsonify({"reply": "⚠️ Please enter a message."})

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
        
        return jsonify({"reply": ai_response})
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"reply": f"❌ Server Error: {str(e)}"})

def run_crawl_background(url, max_pages):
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

@app.route("/crawl", methods=["POST"])
def crawl():
    """
    Endpoint to trigger crawling of a new website in background.
    """
    data = request.json
    url = data.get("url")
    max_pages = data.get("max_pages", 50)
    
    if not url:
        return jsonify({"error": "URL is required"}), 400
    
    if crawl_status["is_crawling"]:
        return jsonify({"error": "A crawl is already in progress"}), 409
    
    # Start background thread
    thread = threading.Thread(target=run_crawl_background, args=(url, max_pages))
    thread.start()
    
    return jsonify({"message": f"Started crawling {url} in background."})

@app.route("/crawl-status", methods=["GET"])
def get_crawl_status():
    return jsonify(crawl_status)

@app.route("/clear-data", methods=["POST"])
def clear_data():
    """
    Endpoint to clear the vector database.
    """
    if crawl_status["is_crawling"]:
        return jsonify({"error": "Cannot clear data while a crawl is in progress."}), 409
    
    from utils import reset_vector_store
    success = reset_vector_store()
    
    if success:
        return jsonify({"message": "Successfully cleared all knowledge base data."})
    else:
        return jsonify({"error": "Failed to clear data."}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
