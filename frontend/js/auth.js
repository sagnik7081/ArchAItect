const API_BASE = "http://127.0.0.1:8000";

// ---------------------
// LOGIN
// ---------------------
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        const res = await fetch(`${API_BASE}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        if (!res.ok) {
            alert("Invalid login");
            return;
        }

        const data = await res.json();

        // 🔑 STORE TOKEN
        localStorage.setItem("token", data.access_token);

        // Redirect
        window.location.href = "dashboard.html";
    });
}

// ---------------------
// REGISTER
// ---------------------
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        const response = await fetch(`${API_BASE}/auth/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        if (!response.ok) {
            alert("Registration failed");
            return;
        }

        alert("Registration successful! Please login.");
        window.location.href = "login.html";
    });
}
