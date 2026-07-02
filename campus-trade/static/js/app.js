const API = "";
const TOKEN_KEY = "campus_trade_token";
const USER_KEY = "campus_trade_user";

function getToken() {
    return localStorage.getItem(TOKEN_KEY) || "";
}

function setToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

function removeToken() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
}

function getUser() {
    try {
        return JSON.parse(localStorage.getItem(USER_KEY)) || null;
    } catch {
        return null;
    }
}

function setUser(user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
}

function isLoggedIn() {
    return !!getToken();
}

function isAdmin() {
    const u = getUser();
    return u && u.role_type === 1;
}

async function request(method, url, data = null) {
    const opts = {
        method,
        headers: { "Content-Type": "application/json" },
    };
    const token = getToken();
    if (token) {
        opts.headers["Authorization"] = "Bearer " + token;
    }
    if (data && method !== "GET") {
        opts.body = JSON.stringify(data);
    }
    const resp = await fetch(API + url, opts);
    const json = await resp.json();
    if (json.code === 401) {
        removeToken();
        showLoginModal();
        throw new Error("请先登录");
    }
    return json;
}

async function apiGet(url) {
    return request("GET", url);
}

async function apiPost(url, data) {
    return request("POST", url, data);
}

async function apiPut(url, data) {
    return request("PUT", url, data);
}

async function apiDelete(url) {
    return request("DELETE", url);
}

function showToast(msg, type = "info") {
    const el = document.createElement("div");
    el.className = "toast toast-" + type;
    el.textContent = msg;
    document.body.appendChild(el);
    setTimeout(() => el.classList.add("show"), 10);
    setTimeout(() => {
        el.classList.remove("show");
        setTimeout(() => el.remove(), 300);
    }, 2500);
}

function formatPrice(price) {
    return "¥" + parseFloat(price || 0).toFixed(2);
}

function formatTime(ts) {
    if (!ts) return "";
    const d = new Date(ts);
    if (isNaN(d.getTime())) return ts;
    return d.getFullYear() + "-" +
        String(d.getMonth() + 1).padStart(2, "0") + "-" +
        String(d.getDate()).padStart(2, "0") + " " +
        String(d.getHours()).padStart(2, "0") + ":" +
        String(d.getMinutes()).padStart(2, "0");
}

function orderStatusText(status) {
    const map = { 0: "待支付", 1: "待发货", 2: "待收货", 3: "已完成", 4: "已取消" };
    return map[status] ?? "未知";
}

function orderStatusClass(status) {
    const map = { 0: "pending", 1: "paid", 2: "shipped", 3: "done", 4: "cancelled" };
    return map[status] ?? "";
}

function goodsStatusText(status) {
    const map = { 0: "已下架", 1: "在售", 2: "已售出" };
    return map[status] ?? "未知";
}

/* ============================================
   商品图片渲染（含 emoji 占位 fallback）
   真实图片缺失时，用分类主题渐变 + 大 emoji 替代
   ============================================ */
const CATEGORY_THEMES = {
    1:  { cls: "cat-digital", emoji: "📱", name: "数码" },
    2:  { cls: "cat-book",    emoji: "📚", name: "教材" },
    3:  { cls: "cat-life",    emoji: "🏠", name: "生活" },
    4:  { cls: "cat-sport",   emoji: "⚽", name: "运动" },
    5:  { cls: "cat-other",   emoji: "📦", name: "其他" },
};

// 根据子分类 id 映射到一级分类（id 范围粗略映射，可后续扩展为 JOIN 查表）
function getCategoryTheme(subCategoryId) {
    if (!subCategoryId) return CATEGORY_THEMES[5];
    if (subCategoryId <= 3)  return CATEGORY_THEMES[1]; // 数码（手机/电脑/配件）
    if (subCategoryId <= 6)  return CATEGORY_THEMES[2]; // 教材
    if (subCategoryId <= 9)  return CATEGORY_THEMES[3]; // 生活
    if (subCategoryId <= 12) return CATEGORY_THEMES[4]; // 运动
    return CATEGORY_THEMES[5];                          // 其他
}

// emoji 渐变占位 DOM
function getGoodsFallbackHTML(goods) {
    const theme = getCategoryTheme(goods.sub_category_id);
    return `<div class="goods-card-placeholder ${theme.cls}">
        <div>${theme.emoji}</div>
        <div class="placeholder-sub">${theme.name}</div>
    </div>`;
}

// 返回完整的图片 HTML：有真实图片用 <img>，否则用占位
// onerror 触发时（如 URL 失效）也用占位替换
function getGoodsImageHTML(goods) {
    if (goods.images) {
        const imgs = goods.images.split(",").filter(Boolean);
        if (imgs.length > 0) {
            const safeGoods = JSON.stringify(goods).replace(/"/g, "&quot;");
            return `<img class="goods-card-img" src="${escHtml(imgs[0])}" alt="${escHtml(goods.title || '')}" onerror="window.__handleImgError(this, ${safeGoods})">`;
        }
    }
    return getGoodsFallbackHTML(goods);
}

// 全局 img 错误处理（保持函数全局可见）
window.__handleImgError = function (img, goods) {
    const wrap = img.parentElement;
    if (wrap) {
        wrap.innerHTML = getGoodsFallbackHTML(goods);
    }
};

// 兼容旧调用（返回占位 URL，给 a 标签 href 或 img src 用）
function getGoodsImage(goods) {
    if (goods.images) {
        const imgs = goods.images.split(",").filter(Boolean);
        if (imgs.length > 0) return imgs[0];
    }
    return "";  // 空字符串，前端判断后渲染占位
}

function updateNav() {
    const nav = document.getElementById("nav-user");
    if (!nav) return;
    const user = getUser();
    if (user) {
        nav.innerHTML = `
            <span class="nav-hello">你好，${escHtml(user.nickname || user.username)}</span>
            <a href="/static/profile.html" class="nav-link">个人中心</a>
            ${isAdmin() ? '<a href="/static/admin.html" class="nav-link nav-admin">管理后台</a>' : ""}
            <a href="#" class="nav-link nav-logout" onclick="doLogout()">退出</a>
        `;
    } else {
        nav.innerHTML = `
            <a href="/static/login.html" class="nav-link">登录</a>
            <a href="/static/login.html?tab=register" class="nav-link nav-register">注册</a>
        `;
    }
}

async function doLogout() {
    try {
        await apiPost("/api/user/logout");
    } catch {}
    removeToken();
    updateNav();
    showToast("已退出登录");
    setTimeout(() => (location.href = "/static/index.html"), 500);
}

function escHtml(str) {
    const d = document.createElement("div");
    d.textContent = str || "";
    return d.innerHTML;
}

function showLoginModal() {
    if (location.pathname.includes("login.html")) return;
    if (confirm("请先登录后再操作，是否前往登录页？")) {
        location.href = "/static/login.html?redirect=" + encodeURIComponent(location.pathname);
    }
}

function getUrlParam(key) {
    return new URLSearchParams(location.search).get(key);
}

function initPage() {
    updateNav();
}