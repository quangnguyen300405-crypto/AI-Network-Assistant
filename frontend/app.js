const API_URL = "http://127.0.0.1:8000";

let authMode = "login"; // "login" | "register"
let token = localStorage.getItem("access_token") || "";
let activeConvId = null;

const dbStatus = document.getElementById("dbStatus");
const tabLogin = document.getElementById("tabLogin");
const tabRegister = document.getElementById("tabRegister");
const authForm = document.getElementById("authForm");
const authEmail = document.getElementById("authEmail");
const authPassword = document.getElementById("authPassword");
const authMsg = document.getElementById("authMsg");
const authBox = document.getElementById("authBox");
const userBox = document.getElementById("userBox");
const userInfo = document.getElementById("userInfo");
const logoutBtn = document.getElementById("logoutBtn");
const newConvBtn = document.getElementById("newConvBtn");
const convList = document.getElementById("convList");
const activeConvTitle = document.getElementById("activeConvTitle");
const activeConvIdEl = document.getElementById("activeConvId");
const messagesContainer = document.getElementById("messagesContainer");
const chatForm = document.getElementById("chatForm");
const promptInput = document.getElementById("promptInput");
const sendPromptBtn = document.getElementById("sendPromptBtn");

function authHeaders(extra = {}) {
  const headers = { "Content-Type": "application/json", ...extra };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  return headers;
}

function addMessage(text, role = "bot") {
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  el.textContent = text;
  messagesContainer.appendChild(el);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
  return el;
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_URL}/db-check`);
    const data = await res.json();
    dbStatus.textContent = res.ok ? `DB: ${data.database || "OK"}` : "DB Error";
  } catch {
    dbStatus.textContent = "Offline";
  }
}

function updateAuthUI(me = null) {
  if (token) {
    authBox.classList.add("hidden");
    userBox.classList.remove("hidden");
    userInfo.textContent = me?.email || me?.username || "Đã đăng nhập";
  } else {
    authBox.classList.remove("hidden");
    userBox.classList.add("hidden");
  }
}

async function fetchMeAndConversations() {
  if (!token) {
    updateAuthUI(null);
    return;
  }
  try {
    const meRes = await fetch(`${API_URL}/users/me`, {
      headers: authHeaders(),
    });
    if (meRes.ok) {
      const meData = await meRes.json();
      updateAuthUI(meData);
    } else {
      updateAuthUI();
    }
    await loadConversations();
  } catch (err) {
    console.error(err);
  }
}

authForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  authMsg.textContent = "Đang xử lý...";
  const identifier = authEmail.value.trim();
  const password = authPassword.value;

  const endpoint = authMode === "login" ? "/users/login" : "/users/register";
  const payload =
  authMode === "login"
    ? { identifier, password }
    : { email: identifier, username: identifier, password };

  try {
    const res = await fetch(`${API_URL}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      authMsg.textContent = Array.isArray(data.detail)
        ? data.detail.map((e) => `${e.loc?.slice(-1)[0] || "field"}: ${e.msg}`).join(" | ")
        : data.detail || `Lỗi ${res.status}`;
      return;
    }

    if (authMode === "register") {
      authMsg.textContent = "Đăng ký thành công! Hãy chuyển sang Đăng nhập.";
      return;
    }

    const receivedToken = data.access_token || data.token || "";
    if (!receivedToken) {
      authMsg.textContent = "Đăng nhập thành công nhưng chưa thấy token trong phản hồi.";
      return;
    }

    token = receivedToken;
    localStorage.setItem("access_token", token);
    authMsg.textContent = "";
    authPassword.value = "";
    await fetchMeAndConversations();
  } catch (err) {
    authMsg.textContent = `Lỗi kết nối: ${err.message}`;
  }
});

logoutBtn.addEventListener("click", () => {
  token = "";
  activeConvId = null;
  localStorage.removeItem("access_token");
  convList.innerHTML = "";
  activeConvTitle.textContent = "Chưa chọn cuộc trò chuyện";
  activeConvIdEl.textContent = "";
  updateAuthUI(null);
});

async function loadConversations() {
  if (!token) return;
  try {
    const res = await fetch(`${API_URL}/conversations/`, {
      headers: authHeaders(),
    });
    if (!res.ok) return;
    const data = await res.json();
    const list = Array.isArray(data) ? data : data.conversations || data.data || [];

    convList.innerHTML = "";
    list.forEach((conv) => {
      const id = conv.id ?? conv.conversation_id;
      const title = conv.title || conv.name || `Hội thoại #${id}`;
      const li = document.createElement("li");
      li.className = "conv-item" + (id === activeConvId ? " active" : "");
      li.textContent = title;
      li.onclick = () => selectConversation(id, title);
      convList.appendChild(li);
    });
  } catch (err) {
    console.error("Lỗi tải hội thoại:", err);
  }
}

newConvBtn.addEventListener("click", async () => {
  if (!token) {
    addMessage("Bạn cần đăng nhập trước khi tạo cuộc trò chuyện.", "bot");
    return;
  }
  try {
    const res = await fetch(`${API_URL}/conversations/`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ title: "Cuộc trò chuyện mạng mới" }),
    });
    const data = await res.json();
    if (!res.ok) {
      addMessage(`Không tạo được hội thoại: ${data.detail || res.status}`, "bot");
      return;
    }
    const id = data.id ?? data.conversation_id;
    const title = data.title || `Hội thoại #${id}`;
    await loadConversations();
    await selectConversation(id, title);
  } catch (err) {
    addMessage(`Lỗi tạo hội thoại: ${err.message}`, "bot");
  }
});

async function selectConversation(id, title) {
  activeConvId = id;
  activeConvTitle.textContent = title;
  activeConvIdEl.textContent = `(ID: ${id})`;
  await loadConversations();

  messagesContainer.innerHTML = "";
  try {
    const res = await fetch(`${API_URL}/conversations/${id}/messages`, {
      headers: authHeaders(),
    });
    if (!res.ok) {
      addMessage(`Không tải được lịch sử tin nhắn (${res.status}).`, "bot");
      return;
    }
    const data = await res.json();
    const msgs = Array.isArray(data) ? data : data.messages || data.data || [];
    msgs.forEach((m) => {
      const roleRaw = (m.role || m.sender || "").toLowerCase();
      const role = roleRaw === "user" || m.is_user === true ? "user" : "bot";
      const content = m.content ?? m.message ?? m.text ?? "";
      if (content) addMessage(content, role);
    });
  } catch (err) {
    addMessage(`Lỗi tải tin nhắn: ${err.message}`, "bot");
  }
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = promptInput.value.trim();
  if (!text) return;
  if (!token) {
    addMessage("Hãy đăng nhập trước khi gửi câu hỏi.", "bot");
    return;
  }
  if (!activeConvId) {
    addMessage("Hãy chọn hoặc bấm '+ Mới' để tạo cuộc trò chuyện trước.", "bot");
    return;
  }

  addMessage(text, "user");
  promptInput.value = "";
  sendPromptBtn.disabled = true;
  const pendingEl = addMessage("Đang suy nghĩ...", "bot");

  try {
    const res = await fetch(`${API_URL}/conversations/${activeConvId}/chat`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({
        content: text,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      const detailText =
        typeof data.detail === "string"
          ? data.detail
          : JSON.stringify(data.detail || "Không rõ");
      pendingEl.textContent = `Lỗi chat (${res.status}): ${detailText}`;
      return;
    }

    const answer =
      data.reply ??
      data.response ??
      data.answer ??
      data.message ??
      data.ai_message?.content ??
      JSON.stringify(data, null, 2);

    pendingEl.textContent = answer;
  } catch (err) {
    pendingEl.textContent = `Lỗi kết nối chat: ${err.message}`;
  } finally {
    sendPromptBtn.disabled = false;
  }
});

tabLogin.addEventListener("click", () => {
  authMode = "login";
  tabLogin.classList.add("active");
  tabRegister.classList.remove("active");
  authMsg.textContent = "";
});

tabRegister.addEventListener("click", () => {
  authMode = "register";
  tabRegister.classList.add("active");
  tabLogin.classList.remove("active");
  authMsg.textContent = "";
});

checkHealth();
fetchMeAndConversations();