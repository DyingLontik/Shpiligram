const API_URL = "http://2.26.22.33"

const token = localStorage.getItem("token")


function avatarHTML(avatar, username) {
    if (avatar) {
        return `<img src="${avatar}" class="friend-avatar" alt="${username}">`
    }
    return `<div class="friend-avatar-placeholder">${username.charAt(0).toUpperCase()}</div>`
}


async function loadRequests() {
    const response = await fetch(`${API_URL}/friends/requests`, {
        headers: { Authorization: `Bearer ${token}` }
    })
    const requests = await response.json()

    const section = document.getElementById("requestsSection")
    const list = document.getElementById("requestsList")
    list.innerHTML = ""

    if (!requests.length) {
        section.style.display = "none"
        return
    }

    section.style.display = "block"

    requests.forEach(user => {
        const div = document.createElement("div")
        div.classList.add("friend-card")
        div.innerHTML = `
            ${avatarHTML(user.avatar, user.username)}
            <div class="friend-info">
                <strong>${user.username}</strong>
                <span class="friend-sub">хочет добавить вас в друзья</span>
            </div>
            <div class="request-actions">
                <button class="accept-btn" onclick="acceptRequest(${user.id})">✓ Принять</button>
                <button class="decline-btn" onclick="declineRequest(${user.id})">✗ Отклонить</button>
            </div>
        `
        list.appendChild(div)
    })
}


async function loadFriends() {
    const response = await fetch(`${API_URL}/friends/`, {
        headers: { Authorization: `Bearer ${token}` }
    })
    const friends = await response.json()

    const friendsList = document.getElementById("friendsList")
    friendsList.innerHTML = ""

    if (!friends.length) {
        friendsList.innerHTML = `<p class="empty-hint">У вас пока нет друзей</p>`
        return
    }

    friends.forEach(friend => {
        const div = document.createElement("div")
        div.classList.add("friend-card")
        div.innerHTML = `
            ${avatarHTML(friend.avatar, friend.username)}
            <div class="friend-info">
                <strong>${friend.username}</strong>
            </div>
            <button class="remove-btn" onclick="removeFriend(${friend.id})">Удалить</button>
        `
        friendsList.appendChild(div)
    })
}


async function addFriend() {
    const input = document.getElementById("friendUsername")
    const username = input.value.trim()

    if (!username) return

    const response = await fetch(`${API_URL}/friends/add/${username}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` }
    })

    const data = await response.json()

    if (!response.ok) {
        alert(data.detail || "Ошибка")
        return
    }

    alert(data.message)
    input.value = ""
    await loadAll()
}


async function acceptRequest(userId) {
    await fetch(`${API_URL}/friends/accept/${userId}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` }
    })
    await loadAll()
}


async function declineRequest(userId) {
    await fetch(`${API_URL}/friends/decline/${userId}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` }
    })
    await loadAll()
}


async function removeFriend(userId) {
    await fetch(`${API_URL}/friends/remove/${userId}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` }
    })
    await loadFriends()
}


async function loadAll() {
    await loadRequests()
    await loadFriends()
}


document
    .getElementById("addFriendBtn")
    .addEventListener("click", addFriend)


loadAll()