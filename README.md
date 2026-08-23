# 🚀 Modern AI Chatbot - One-Click Ready

This is a premium, RAG-based AI chatbot built with **FastAPI**, **LangChain**, and **Google Gemini**. It features a stunning, modern UI with glassmorphism effects and real-time knowledge syncing.

## ✨ Key Features
- **One-Click Run**: Just execute `./start.sh` and everything is handled for you.
- **Modern UI**: A SaaS-level interface with dark mode and vibrant gradients.
- **Recursive Web Crawling**: Index entire websites recursively to train your bot.
- **FastAPI-powered**: High-performance, asynchronous backend.
- **Glassmorphism Design**: Premium visual aesthetics as per modern market trends.

## 🛠️ How to Run

### 1. Prerequisities
- Python 3.10+
- A Google Gemini API Key (Get it from [Google AI Studio](https://aistudio.google.com/app/apikey))

### 2. Launching
Simply run the following command in your terminal:

```bash
chmod +x start.sh
./start.sh
```

The script will:
- Create a virtual environment (`venv`).
- Install all dependencies.
- Ask you to enter your API key if it's missing in `.env`.
- Start the server at **http://localhost:8000**.

## 🧠 How to Use
1. **Sync Knowledge**: Enter a URL on the sidebar (e.g., your documentation site) and click **Sync Knowledge**.
2. **Chat**: Once synced, start chatting with your AI which now knows everything about the provided website!
3. **Reset**: Use the **Reset Global Database** button if you want to wipe the knowledge and start fresh.

## 📂 Project Structure
- `main.py`: The FastAPI backend entry point.
- `index.html`: The modern SPA frontend.
- `utils.py`: The core RAG logic (LangChain + ChromaDB).
- `web_crawler.py`: Handles recursive website data extraction.
- `start.sh`: The one-click automation tool.

---
Built with ❤️ by your AI Coding Assistant.
