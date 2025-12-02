// ===============================
// NOVA CHAT MANAGER (FIXED)
// ===============================

class ChatManager {
    constructor() {
        this.chatHistory = [];
        this.apiUrl = window.ZUNO_CONFIG?.API_URL || "http://localhost:5000/api";

        this.loadChatHistory();
        this.setupChatEvents();
    }

    setupChatEvents() {
        document.getElementById("chat-send-btn")?.addEventListener("click", () => {
            this.sendMessage();
        });

        const input = document.getElementById("chat-input");
        input?.addEventListener("keypress", (e) => {
            if (e.key === "Enter") {
                e.preventDefault();
                this.sendMessage();
            }
        });

        document.getElementById("clear-chat-btn")?.addEventListener("click", () => {
            this.clearChat();
        });

        document.getElementById("back-btn")?.addEventListener("click", () => {
            this.hideChat();
        });
    }

    showChat() {
        document.getElementById("main-interface")?.classList.add("d-none");
        document.getElementById("chat-interface")?.classList.remove("d-none");
        this.renderHistory();
    }

    hideChat() {
        document.getElementById("chat-interface")?.classList.add("d-none");
        document.getElementById("main-interface")?.classList.remove("d-none");
    }

    async sendMessage() {
        const input = document.getElementById("chat-input");
        const text = input.value.trim();
        if (!text) return;

        this.addMessage("user", text);
        input.value = "";

        this.showTyping();

        try {
            const res = await fetch(`${this.apiUrl}/chat`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    message: text,
                    history: this.chatHistory.map((m) => ({
                        role: m.sender === "user" ? "user" : "assistant",
                        content: m.message
                    }))
                }),
            });

            const data = await res.json().catch(() => ({}));
            this.hideTyping();

            // -------- FIXED KEY (ALWAYS AVAILABLE) ----------
            const botReply =
                data.reply ||
                data.answer ||
                data.bot ||
                data.message ||
                data.output ||
                null;

            if (data.success && botReply) {
                this.addMessage("assistant", botReply);
            } else {
                this.addMessage("assistant", "Sorry, an error occurred.");
            }
        } catch (err) {
            console.log("Chat error:", err);
            this.hideTyping();
            this.addMessage("assistant", "Backend offline — using offline mode.");
        }
    }

    addMessage(sender, text) {
        const msg = {
            sender,
            message: text,
            timestamp: new Date().toISOString(),
        };

        this.chatHistory.push(msg);
        this.saveChatHistory();
        this.renderMessage(msg);
    }

    renderMessage(msg) {
        const box = document.getElementById("chat-messages");

        const div = document.createElement("div");
        div.className = `msg ${msg.sender}`;

        div.innerHTML = `
            <div class="bubble">${msg.message.replace(/\n/g, "<br>")}</div>
        `;

        box.appendChild(div);
        box.scrollTop = box.scrollHeight;
    }

    renderHistory() {
        const box = document.getElementById("chat-messages");
        box.innerHTML = "";
        this.chatHistory.forEach((msg) => this.renderMessage(msg));
    }

    showTyping() {
        const box = document.getElementById("chat-messages");
        const div = document.createElement("div");
        div.id = "typing";
        div.className = "msg assistant";
        div.innerHTML = `<div class="bubble">Typing...</div>`;
        box.appendChild(div);
        box.scrollTop = box.scrollHeight;
    }

    hideTyping() {
        document.getElementById("typing")?.remove();
    }

    clearChat() {
        this.chatHistory = [];
        this.saveChatHistory();
        this.renderHistory();
    }

    saveChatHistory() {
        localStorage.setItem("nova_chat_history", JSON.stringify(this.chatHistory));
    }

    loadChatHistory() {
        const saved = localStorage.getItem("nova_chat_history");
        this.chatHistory = saved ? JSON.parse(saved) : [];
    }
}

window.chatManager = new ChatManager();
