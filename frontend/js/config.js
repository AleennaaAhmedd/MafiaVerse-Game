// config.js MafiaVerse Frontend Config
// Sirf yahan URL change karo baaki sab files automatically update ho jaayengi

// Agar tum apne PC pe khel rahi ho:
const API_BASE = "http://192.168.100.84:8000";

// Agar dost ke PC pe switch karna ho to uska IP daalo:
// const API_BASE = "http://192.168.1.5:8000";  (Example)

// Helper Functions Sab pages use karenge

// Token save/load/delete
function saveToken(token, username) {
    localStorage.setItem("mafiaverse_token", token);
    localStorage.setItem("mafiaverse_user", username);
}

function getToken() {
    return localStorage.getItem("mafiaverse_token");
}

function getUsername() {
    return localStorage.getItem("mafiaverse_user");
}

function clearToken() {
    localStorage.removeItem("mafiaverse_token");
    localStorage.removeItem("mafiaverse_user");
}

function isLoggedIn() {
    return !!getToken();
}

// Redirect if not logged in
function requireLogin() {
    if (!isLoggedIn()) {
        window.location.href = "login.html";
    }
}

// Redirect if already logged in
function redirectIfLoggedIn() {
    if (isLoggedIn()) {
        window.location.href = "dashboard.html";
    }
}

// API call helper token automatically attach hoga
async function apiCall(endpoint, method = "GET", body = null) {
    const headers = { "Content-Type": "application/json" };
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const options = { method, headers };
    if (body) options.body = JSON.stringify(body);

    try {
        const res = await fetch(`${API_BASE}${endpoint}`, options);
        const data = await res.json();
        if (!res.ok) {
            throw new Error(data.detail || "Server error");
        }
        return data;
    } catch (err) {
        throw err;
    }
}

// Show message (toast style)
function showMsg(msg, type = "success") {
    let toast = document.getElementById("toast");
    if (!toast) {
        toast = document.createElement("div");
        toast.id = "toast";
        document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.className = `toast toast-${type} show`;
    setTimeout(() => toast.classList.remove("show"), 3500);
}

// Store/get game state in localStorage
function saveGameState(key, value) {
    localStorage.setItem(`mafiaverse_${key}`, JSON.stringify(value));
}

function getGameState(key) {
    const val = localStorage.getItem(`mafiaverse_${key}`);
    return val ? JSON.parse(val) : null;
}
