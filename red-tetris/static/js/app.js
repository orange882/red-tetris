var TOKEN_KEY = "red_tetris_token";

function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}

function saveToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem("username");
    localStorage.removeItem("role_type");
}

function getHeaders() {
    var headers = {"Content-Type": "application/json"};
    var token = getToken();
    if (token) {
        headers["Authorization"] = "Bearer " + token;
    }
    return headers;
}

async function apiPost(url, data) {
    try {
        var response = await fetch(url, {
            method: "POST",
            headers: getHeaders(),
            body: JSON.stringify(data)
        });
        return await response.json();
    } catch (e) {
        console.error("API POST error:", e);
        return {code: 500, msg: "网络错误", data: null};
    }
}

async function apiGet(url) {
    try {
        var response = await fetch(url, {
            method: "GET",
            headers: getHeaders()
        });
        return await response.json();
    } catch (e) {
        console.error("API GET error:", e);
        return {code: 500, msg: "网络错误", data: null};
    }
}

function showToast(msg, type) {
    var toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = msg;
    toast.className = "toast " + (type || "success") + " show";
    setTimeout(function() {
        toast.className = "toast";
    }, 2500);
}

function escapeHtml(str) {
    if (!str) return "";
    return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function checkLoginAndRedirect() {
    var token = getToken();
    if (token) {
        var res = await apiGet("/api/user/info");
        if (res.code === 200) {
            window.location.href = "/game.html";
        } else {
            clearToken();
        }
    }
}

async function doLogout() {
    await apiPost("/api/user/logout", {});
    clearToken();
    window.location.href = "/login.html";
}