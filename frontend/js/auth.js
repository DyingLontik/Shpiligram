async function register() {

    const username =
        document.getElementById("username").value

    const email =
        document.getElementById("email").value

    const password =
        document.getElementById("password").value

    const response = await fetch(
        `${API_URL}/register`,
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                username,
                email,
                password
            })
        }
    )

    const data = await response.json()

    console.log(data)


    window.location.href = "./login.html"
}


async function login() {

    const email =
        document.getElementById("email").value

    const password =
        document.getElementById("password").value

    const formData = new FormData()

    formData.append(
        "username",
        email
    )

    formData.append(
        "password",
        password
    )

    const response = await fetch(
        `${API_URL}/login`,
        {
            method: "POST",
            body: formData
        }
    )

    const data = await response.json()

    if (!response.ok) {

        alert(data.detail || "Ошибка входа")

        return
    }

    localStorage.setItem(
        "token",
        data.access_token
    )

    localStorage.setItem(
        "username",
        data.username
    )



    window.location.href = "/chat.html"
}