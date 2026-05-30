const API_URL =
    "http://2.26.22.33"

const token =
    localStorage.getItem("token")


async function loadProfile() {

    const response =
        await fetch(
            `${API_URL}/profile/me`,
            {
                headers: {
                    Authorization:
                        `Bearer ${token}`
                }
            }
        )

    const user =
        await response.json()
    
    document.getElementById(
        "messagesCount"
    ).textContent =
        user.messages_count

    document.getElementById(
        "friendsCount"
    ).textContent =
        user.friends_count

    document.getElementById(
        "chatsCount"
    ).textContent =
        user.chats_count

    document.getElementById(
        "username"
    ).textContent =
        user.username

    document.getElementById(
        "email"
    ).textContent =
        user.email

    if (user.avatar) {

        document.getElementById(
            "avatar"
        ).src =
            user.avatar +
            "?t=" +
            Date.now()
    }
}

document
    .getElementById(
        "uploadAvatarBtn"
    )
    .addEventListener(
        "click",
        uploadAvatar
    )


async function uploadAvatar() {

    const file =
        document.getElementById(
            "avatarInput"
        )
        .files[0]

    if (!file) {

        alert(
            "Выберите файл"
        )

        return
    }

    const formData =
        new FormData()

    formData.append(
        "file",
        file
    )

    const response =
        await fetch(
            `${API_URL}/profile/avatar`,
            {
                method: "POST",

                headers: {
                    Authorization:
                        `Bearer ${token}`
                },

                body: formData
            }
        )

    const data =
        await response.json()

    document.getElementById(
        "avatar"
    ).src =
        data.avatar +
        "?t=" +
        Date.now()
}

loadProfile()