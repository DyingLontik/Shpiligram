const API_URL = "http://2.26.22.33"
const WS_URL  = "ws://2.26.22.33"

const token = localStorage.getItem("token")

let socket        = null
let currentChatId = null

window.addEventListener("error", (e) => {
    e.preventDefault()
    console.error("[global error]", e.message, e.filename, e.lineno)
    return true
})

window.addEventListener("unhandledrejection", (e) => {
    e.preventDefault()
    console.error("[unhandled promise]", e.reason)
})

window.addEventListener("beforeunload", (e) => {
    console.warn("[beforeunload] страница уходит! socket state:", socket?.readyState, "chatId:", currentChatId)
})

document.querySelector(".message-input").addEventListener("submit", (e) => {
    e.preventDefault()
    e.stopPropagation()
    sendMessage()
})

document.getElementById("messageInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault()
        e.stopPropagation()
        sendMessage()
    }
})

function isMobile() {
    return window.innerWidth <= 768
}

function openMobileChat() {
    if (!isMobile()) return
    document.querySelector(".chat-container").classList.add("mobile-open")
    document.querySelector(".chat-list").classList.add("mobile-hidden")
    document.getElementById("chatBackBtn").style.display = "flex"
}

function closeMobileChat() {
    document.querySelector(".chat-container").classList.remove("mobile-open")
    document.querySelector(".chat-list").classList.remove("mobile-hidden")
    document.getElementById("chatBackBtn").style.display = "none"
    if (socket) {
        socket.onclose = null
        socket.close(1000)
        socket = null
    }
    currentChatId = null
}

// ──────────────────────────────────────────────────────────────────────────

async function loadChats() {
    try {
        const res = await fetch(`${API_URL}/chats/`, {
            headers: { Authorization: `Bearer ${token}` }
        })
        if (!res.ok) return

        const chats = await res.json()
        const list  = document.getElementById("chatsList")
        list.innerHTML = ""

        chats.forEach(chat => {
            const div = document.createElement("div")
            div.className = "chat-item"
            div.dataset.chatId = chat.chat_id

            const avatar = chat.avatar
                ? `<img src="${chat.avatar}?t=${Date.now()}" alt="">`
                : (chat.username || "?")[0].toUpperCase()

            div.innerHTML = `
                <div class="chat-item-avatar">
                    ${avatar}
                </div>

                <div class="chat-item-name">
                    ${escapeHtml(chat.username)}
                </div>
            `
            div.addEventListener("mousedown", (e) => {
                e.preventDefault()
            })
            div.addEventListener("click", (e) => {
                e.preventDefault()
                e.stopPropagation()
                document.querySelectorAll(".chat-item")
                        .forEach(el => el.classList.remove("active"))
                div.classList.add("active")
                openChat(
                    chat.chat_id,
                    chat.username,
                    chat.avatar
                )
            })

            list.appendChild(div)
        })
    } catch(err) {
        console.error("[loadChats error]", err)
    }
}



async function openChat(chatId, username, avatar) {
    try {
        currentChatId = chatId

        document.getElementById("chatTitle").innerText = username
        document.getElementById("chatStatus").innerText = "online"

        const avatarEl = document.getElementById("chatAvatar")

        if (avatar) {

            avatarEl.innerHTML = `
                <img
                    src="${avatar}?t=${Date.now()}"
                    alt=""
                >
            `

        } else {

            avatarEl.innerText =
                (username || "?")[0].toUpperCase()
        }

        const box = document.getElementById("messages")
        box.innerHTML = ""

        // история
        const res = await fetch(`${API_URL}/chats/${chatId}/messages`, {
            headers: { Authorization: `Bearer ${token}` }
        })
        if (res.ok) {
            const msgs = await res.json()
            const me   = localStorage.getItem("username")
            msgs.forEach(m => addMessage(m.username, m.text, m.username === me))
        }
        if (socket) {
            socket.onclose = null
            socket.close(1000)
            socket = null
        }

        connectSocket(chatId)
        openMobileChat()
        document.getElementById("messageInput").focus()
    } catch(err) {
        console.error("[openChat error]", err)
    }
}


function connectSocket(chatId) {
    try {
        const ws = new WebSocket(`${WS_URL}/chats/ws/${chatId}?token=${token}`)
        socket = ws

        ws.onopen = () => console.log("WS open, chat", chatId)

        ws.onmessage = (e) => {
            try {
                const data = JSON.parse(e.data)
                const me   = localStorage.getItem("username")
                addMessage(data.username, data.message, data.username === me)
            } catch(err) {
                console.error("[ws.onmessage error]", err)
            }
        }

        ws.onerror = (e) => {
            console.error("WS error event (не критично)", e)
        }

        ws.onclose = (e) => {
            console.log("WS closed, code:", e.code, "clean:", e.wasClean)

            if (
                socket === ws &&
                currentChatId === chatId &&
                e.code !== 1000 &&
                e.code !== 4001
            ) {
                console.log("Reconnecting in 1.5s...")
                setTimeout(() => {
                    if (currentChatId === chatId) connectSocket(chatId)
                }, 1500)
            }
        }
    } catch(err) {
        console.error("[connectSocket error]", err)
    }
}


function sendMessage() {
    try {
        const input = document.getElementById("messageInput")
        const text  = input.value.trim()

        if (!text) return

        if (!socket || socket.readyState !== WebSocket.OPEN) {
            console.warn("Socket not ready:", socket?.readyState)
            return
        }

        socket.send(text)
        input.value = ""
        input.focus()
    } catch(err) {
        console.error("[sendMessage error]", err)
    }
}


function addMessage(username, text, isMine = false) {
    const box = document.getElementById("messages")

    const div = document.createElement("div")
    div.classList.add("message", isMine ? "my-message" : "other-message")

    div.innerHTML = `
        <div class="message-username">${escapeHtml(username)}</div>
        <div class="message-bubble">
            <div class="message-text">${escapeHtml(text)}</div>
        </div>
    `

    box.appendChild(div)
    box.scrollTop = box.scrollHeight
}


function escapeHtml(str) {
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
}

function isMobile() {
    return window.innerWidth <= 768
}

function openMobileChat() {
    if (!isMobile()) return
    document.querySelector(".chat-container").classList.add("mobile-open")
    document.querySelector(".chat-list").classList.add("mobile-hidden")
    document.getElementById("chatBackBtn").style.display = "flex"
}

function closeMobileChat() {
    document.querySelector(".chat-container").classList.remove("mobile-open")
    document.querySelector(".chat-list").classList.remove("mobile-hidden")
    document.getElementById("chatBackBtn").style.display = "none"
    if (socket) {
        socket.onclose = null
        socket.close(1000)
        socket = null
    }
    currentChatId = null
}

loadChats()