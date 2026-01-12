const API_URL = "http://localhost:8000";

async function ingestVideo() {
    const url = document.getElementById("video-url").value;
    const btn = document.getElementById("ingest-btn");
    const loader = document.getElementById("loader");
    const status = document.getElementById("system-status");
    const inputField = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    if (!url) return alert("Please enter a YouTube URL");

    // UI Loading State
    btn.disabled = true;
    loader.style.display = "block";
    status.innerText = "Processing video...";

    try {
        const response = await fetch(`${API_URL}/ingest`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (response.ok) {
            status.innerText = "Video Ready ✅";
            inputField.disabled = false;
            sendBtn.disabled = false;
            addMessage("bot", "Video processed! What would you like to know?");
        } else {
            status.innerText = "Error ❌";
            alert(data.detail);
        }
    } catch (error) {
        console.error(error);
        alert("Failed to connect to backend");
    } finally {
        btn.disabled = false;
        loader.style.display = "none";
    }
}

async function sendMessage() {
    const input = document.getElementById("user-input");
    const question = input.value.trim();
    if (!question) return;

    addMessage("user", question);
    input.value = "";

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();
        addMessage("bot", data.response);
    } catch (error) {
        addMessage("bot", "Sorry, something went wrong.");
    }
}

function addMessage(sender, text) {
    const history = document.getElementById("chat-window");
    const div = document.createElement("div");
    div.classList.add("message", sender === "user" ? "user-message" : "bot-message");
    div.innerText = text;
    history.appendChild(div);
    history.scrollTop = history.scrollHeight;
}

function handleEnter(event) {
    if (event.key === "Enter") sendMessage();
}