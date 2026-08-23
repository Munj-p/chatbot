const chatInput = document.querySelector(".chat-input textarea");
const sendChatBtn = document.querySelector("#send-btn");
const chatBox = document.querySelector(".chatbox");
const chatbotToggler = document.querySelector(".chatbot-toggler");
const chatbotCloseBtn = document.querySelector(".close-btn");

let userMessage;
let chatHistory = []; // Store the conversation history

// Use dynamic API URL based on current origin, with fallback to localhost:5000
let apiOrigin = window.location.origin;
if (apiOrigin === "null" || apiOrigin.startsWith("file://")) {
    apiOrigin = "http://localhost:5000";
}
const API_URL = apiOrigin + "/chat";

/**
 * Configure Marked.js for markdown rendering
 */
marked.setOptions({
    breaks: true,
    gfm: true
});

const createChatLi = (message, className) => {
    const chatLi = document.createElement("li");
    chatLi.classList.add("chat", className);
    
    let chatContent = className === "outgoing" 
        ? `<div class="message-content"><p></p></div>` 
        : `<span class="avatar material-symbols-rounded">robot_2</span><div class="message-content"><p></p></div>`;
    
    chatLi.innerHTML = chatContent;
    
    const pElement = chatLi.querySelector("p");
    if (className === "outgoing") {
        pElement.textContent = message;
    } else {
        pElement.innerHTML = message;
    }
    
    return chatLi;
};

const generateResponse = async (incomingChatDiv) => {
    const messageElement = incomingChatDiv.querySelector("p");

    const requestOptions = {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            message: userMessage,
            history: chatHistory
        }),
    };

    try {
        const response = await fetch(API_URL, requestOptions);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.reply || "Server Error");
        }

        const botReply = data.reply;
        
        // Render Markdown with a small delay for smoother feel
        messageElement.innerHTML = marked.parse(botReply);

        // Update history
        chatHistory.push({ user: userMessage, bot: botReply });

        // Limit history to last 10 exchanges
        if (chatHistory.length > 10) chatHistory.shift();

    } catch (error) {
        console.error("Error fetching response:", error);
        messageElement.classList.add("error");
        messageElement.textContent = "Oops! Something went wrong. " + error.message;
    } finally {
        chatBox.scrollTo({ top: chatBox.scrollHeight, behavior: "smooth" });
    }
};

const handleChat = () => {
    userMessage = chatInput.value.trim();
    if (!userMessage) return;

    chatInput.value = "";
    chatInput.style.height = "auto";
    
    chatBox.appendChild(createChatLi(userMessage, "outgoing"));
    chatBox.scrollTo({ top: chatBox.scrollHeight, behavior: "smooth" });

    // Thinking state animation (dots)
    setTimeout(() => {
        const incomingChatDiv = createChatLi('<span class="dot"></span><span class="dot"></span><span class="dot"></span>', "incoming");
        chatBox.appendChild(incomingChatDiv);
        chatBox.scrollTo({ top: chatBox.scrollHeight, behavior: "smooth" });
        generateResponse(incomingChatDiv);
    }, 400);
};

// Auto-resize textarea
chatInput.addEventListener("input", () => {
    chatInput.style.height = "auto";
    chatInput.style.height = `${chatInput.scrollHeight}px`;
    sendChatBtn.disabled = !chatInput.value.trim();
});

chatbotToggler.addEventListener("click", () =>
    document.body.classList.toggle("show-chatbox")
);

chatbotCloseBtn.addEventListener("click", () =>
    document.body.classList.remove("show-chatbox")
);

sendChatBtn.addEventListener("click", handleChat);

chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && window.innerWidth > 800) {
        e.preventDefault();
        handleChat();
    }
});
