"use strict";

const el = id => document.getElementById(id);
const chatMessages = el("chat-messages");
const chatIntro = el("chat-intro");
const questionInput = el("question");
const sendButton = el("send-button");

let token = null;
let user = null;
let conversationId = null;
let generation = 0;
let chatBusy = false;
let guestReady = false;
let currentPanel = "chat";
let privateUploads = [];
let previousFocus = null;

const isPrivate = () => Boolean(token && user);
const isAdmin = () => isPrivate() && (user.role === "admin" || user.admin === true);
const status = (id, message) => { el(id).textContent = message; };

async function api(path, options = {}, authenticated = false) {
  const headers = new Headers(options.headers || {});
  if (authenticated) {
    if (!token) throw new Error("Please log in first.");
    headers.set("Authorization", `Bearer ${token}`);
  }
  const response = await fetch(path, {
    credentials: "same-origin",
    cache: "no-store",
    ...options,
    headers
  });
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : {detail: await response.text()};
  if (!response.ok) {
    if (authenticated && response.status === 401 && token) {
      signOut("Your session expired. Please sign in again.");
    }
    throw new Error(typeof data.detail === "string" ? data.detail : `HTTP ${response.status}`);
  }
  return data;
}

function switchPanel(name) {
  currentPanel = name;
  document.querySelectorAll(".panel").forEach(panel => {
    panel.classList.toggle("active", panel.id === `${name}-panel`);
  });
  document.querySelectorAll(".nav-item").forEach(button => {
    button.classList.toggle("active", button.dataset.panel === name);
  });
  el("current-panel").textContent = ({
    chat: "KNOWLEDGE", documents: "DOCUMENTS", approvals: "APPROVALS", metrics: "METRICS"
  })[name] || "KNOWLEDGE";
  if (name === "documents") void loadDocuments();
  if (name === "approvals") void loadApprovals();
  if (name === "metrics") void loadMetrics();
}

function resetChatUI() {
  chatMessages.replaceChildren();
  chatMessages.classList.remove("has-messages");
  chatIntro.classList.remove("hidden");
  conversationId = null;
  updateHistoryButton();
}

function updateHistoryButton() {
  el("load-history").disabled = !isPrivate() || !conversationId || chatBusy;
}

function setBusy(value) {
  chatBusy = value;
  sendButton.disabled = value;
  questionInput.disabled = value;
  el("new-chat").disabled = value;
  updateHistoryButton();
}

function addMessage(role, content, sources = []) {
  chatIntro.classList.add("hidden");
  chatMessages.classList.add("has-messages");
  const box = document.createElement("div");
  box.className = `message ${role}`;
  const heading = document.createElement("strong");
  heading.textContent = role === "user" ? "You" : "AXIOM AI";
  const body = document.createElement("div");
  body.textContent = String(content || "");
  box.append(heading, body);
  if (Array.isArray(sources)) sources.forEach((source, index) => {
    const item = document.createElement("div");
    item.className = "citation";
    const title = document.createElement("strong");
    title.textContent = `[${source.index ?? index + 1}] ${source.title || source.metadata?.title || "Document"}`;
    const excerpt = document.createElement("div");
    excerpt.textContent = source.excerpt || source.text || "";
    item.append(title, excerpt);
    box.append(item);
  });
  chatMessages.append(box);
  box.scrollIntoView({block: "nearest"});
}

function applyMode() {
  const privateMode = isPrivate();
  el("sidebar-mode").textContent = privateMode ? "Private Workspace" : "Guest Workspace";
  el("sidebar-caption").textContent = privateMode
    ? "Authenticated · Private documents" : "Temporary session · No login";
  el("sidebar-auth").classList.toggle("hidden", privateMode);
  el("auth-open").classList.toggle("hidden", privateMode);
  el("logout").classList.toggle("hidden", !privateMode);
  el("identity").classList.toggle("hidden", !privateMode);
  el("identity").textContent = privateMode ? `${user.email} (${user.role})` : "";
  el("mode-badge").textContent = privateMode ? "● Private Mode" : "● Guest Mode";
  el("intro-description").textContent = privateMode
    ? "Ask about your private documents. Your saved conversation belongs to your account."
    : "Ask about sample policies or upload a temporary document. No account needed.";
  el("suggestions").classList.toggle("hidden", privateMode);
  el("documents-description").textContent = privateMode
    ? "Upload private documents and use semantic search with your account."
    : "Explore sample policies or upload up to five temporary documents.";
  el("upload-description").textContent = privateMode
    ? "PDF, DOCX, TXT or MD · Up to 10 MB · Stored in your private knowledge base"
    : "PDF, DOCX, TXT or MD · Up to 10 MB · Guest files are temporary";
  el("document-list-title").textContent = privateMode
    ? "Documents uploaded in this browser session" : "Available Documents";
  el("search-query").maxLength = privateMode ? 2000 : 500;
  questionInput.maxLength = privateMode ? 2000 : 500;
  el("load-history").classList.toggle("hidden", !privateMode);
  updateHistoryButton();
  status("chat-status", privateMode
    ? "Private mode. Ask about your uploaded documents."
    : "Guest mode. Answers use temporary or fictional sample documents.");
  status("upload-status", "");
  el("search-results").replaceChildren();
  el("document-list").replaceChildren();
  if (currentPanel === "documents") void loadDocuments();
  if (currentPanel === "approvals") void loadApprovals();
  if (currentPanel === "metrics") void loadMetrics();
}

function switchAuth(mode) {
  const signup = mode === "signup";
  el("login-form").classList.toggle("hidden", signup);
  el("signup-form").classList.toggle("hidden", !signup);
  el("show-login").classList.toggle("active", !signup);
  el("show-signup").classList.toggle("active", signup);
  el("auth-title").textContent = signup ? "Create your account" : "Welcome back";
  el("auth-description").textContent = signup
    ? "Create a private knowledge workspace."
    : "Sign in to your private AI knowledge workspace.";
  status("login-status", "");
}

function openAuth(mode = "login") {
  previousFocus = document.activeElement;
  switchAuth(mode);
  el("auth-modal").classList.remove("hidden");
  document.body.classList.add("modal-open");
  el("auth-close").focus();
}

function closeAuth() {
  el("auth-modal").classList.add("hidden");
  document.body.classList.remove("modal-open");
  if (previousFocus && typeof previousFocus.focus === "function") previousFocus.focus();
}

function signOut(message = "") {
  generation += 1;
  token = null;
  user = null;
  conversationId = null;
  privateUploads = [];
  el("password").value = "";
  el("signup-password").value = "";
  el("signup-confirm").value = "";
  resetChatUI();
  applyMode();
  if (message) status("chat-status", message);
  // JWTs are kept in memory only; logout discards this tab's access token.
}

async function signIn(email, password) {
  const params = new URLSearchParams({username: email, password});
  const login = await api("/api/auth/login", {method: "POST", body: params});
  if (!login.access_token) throw new Error("Login did not return an access token.");
  // Confirm identity before switching UI to private mode.
  const previousToken = token;
  token = login.access_token;
  let identity;
  try {
    identity = await api("/api/auth/me", {}, true);
  } catch (error) {
    token = previousToken;
    throw error;
  }
  generation += 1;
  user = identity;
  privateUploads = [];
  resetChatUI();
  applyMode();
  closeAuth();
  switchPanel("chat");
}

async function ask(text) {
  const question = text.trim();
  if (!question || chatBusy || question.length < 3) return;
  const requestGeneration = generation;
  const privateMode = isPrivate();
  const requestedConversationId = conversationId;
  setBusy(true);
  addMessage("user", question);
  questionInput.value = "";
  status("chat-status", "AXIOM is generating an answer...");
  try {
    let result;
    if (privateMode) {
      const body = {question};
      if (requestedConversationId) body.conversation_id = requestedConversationId;
      result = await api("/api/chat", {
        method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)
      }, true);
    } else {
      result = await api("/api/guest/chat", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({question})
      });
    }
    if (generation !== requestGeneration) return;
    if (privateMode) conversationId = result.conversation_id || conversationId;
    addMessage("assistant", result.answer || "No answer returned.", result.sources || []);
    status("chat-status", result.status === "no_evidence"
      ? "No relevant document evidence found." : `Status: ${result.status || "completed"}`);
  } catch (error) {
    if (generation === requestGeneration) {
      addMessage("assistant", `Request failed: ${error.message}`);
      status("chat-status", "Request failed.");
    }
  } finally {
    setBusy(false);
    updateHistoryButton();
  }
}

function documentRow(title, detail, text = "") {
  const row = document.createElement("div");
  row.className = "document-row";
  const heading = document.createElement("strong");
  heading.textContent = `▤ ${title}`;
  const caption = document.createElement("small");
  caption.textContent = detail;
  row.append(heading, caption);
  if (text) {
    const body = document.createElement("p");
    body.textContent = text;
    row.append(body);
  }
  return row;
}

async function loadDocuments() {
  const container = el("document-list");
  const requestGeneration = generation;
  container.textContent = "Loading documents...";
  try {
    if (isPrivate()) {
      container.replaceChildren();
      privateUploads.forEach(doc => container.append(documentRow(doc.title, "Private · Uploaded this browser session")));
      if (!privateUploads.length) {
        container.textContent = "No uploads in this browser session. Existing private documents remain searchable, but this API has no private document-list endpoint.";
      }
    } else {
      const result = await api("/api/guest/documents");
      if (requestGeneration !== generation) return;
      container.replaceChildren();
      (result.samples || []).forEach(doc => container.append(documentRow(doc.title, "Fictional sample")));
      (result.uploads || []).forEach(doc => container.append(documentRow(doc.title, "Temporary guest document")));
      if (!container.children.length) container.textContent = "No documents available.";
    }
  } catch (error) {
    if (requestGeneration === generation) container.textContent = `Error: ${error.message}`;
  }
}

async function loadApprovals() {
  const content = el("approvals-content");
  const requestGeneration = generation;
  if (!isAdmin()) {
    content.textContent = isPrivate()
      ? "Approval decisions require an administrator account. You can request approval for sensitive actions via private chat."
      : "Guest preview: approving or rejecting requests requires administrator access.";
    return;
  }
  content.textContent = "Loading approval requests...";
  try {
    const data = await api("/api/approvals", {}, true);
    if (generation !== requestGeneration) return;
    content.replaceChildren();
    if (!data.approvals?.length) { content.textContent = "No approval requests found."; return; }
    for (const item of data.approvals) {
      const card = documentRow(item.question || "Approval request", `${item.status || "unknown"} · ${item.requester || "unknown requester"}`);
      if (item.status === "pending") {
        const actions = document.createElement("div");
        actions.className = "approval-actions";
        for (const [label, approve] of [["Approve", true], ["Reject", false]]) {
          const button = document.createElement("button");
          button.type = "button";
          button.textContent = label;
          button.className = "approval-button";
          button.addEventListener("click", async () => {
            if (!window.confirm(`${label} this request? This records a decision; it does not execute the action.`)) return;
            button.disabled = true;
            try {
              await api(`/api/approvals/${encodeURIComponent(item.id)}/decision`, {
                method: "POST", headers: {"Content-Type": "application/json"},
                body: JSON.stringify({approve})
              }, true);
              if (generation === requestGeneration) void loadApprovals();
            } catch (error) { if (generation === requestGeneration) status("chat-status", error.message); }
            finally { button.disabled = false; }
          });
          actions.append(button);
        }
        card.append(actions);
      }
      content.append(card);
    }
  } catch (error) {
    if (generation === requestGeneration) content.textContent = `Could not load approvals: ${error.message}`;
  }
}

async function loadMetrics() {
  const content = el("metrics-content");
  const requestGeneration = generation;
  if (!isAdmin()) {
    content.textContent = "Live administrator metrics are restricted to authorized administrators.";
    return;
  }
  content.textContent = "Loading administrator metrics...";
  try {
    const [metrics, guardrails] = await Promise.all([
      api("/api/admin/metrics", {}, true),
      api("/api/admin/guardrails", {}, true)
    ]);
    if (generation !== requestGeneration) return;
    const documents = (metrics.documents || []).map(item => `${item.status}: ${item.total}`).join(" · ") || "No document data";
    const events = (guardrails.events || []).map(item => `${item.action}: ${item.total}`).join(" · ") || "No guardrail events";
    content.textContent = `Documents — ${documents}. Guardrails — ${events}.`;
  } catch (error) {
    if (generation === requestGeneration) content.textContent = `Could not load metrics: ${error.message}`;
  }
}

async function loadConversationHistory() {
  if (!isPrivate() || !conversationId || chatBusy) return;
  const requestGeneration = generation;
  const requestedId = conversationId;
  status("chat-status", "Loading conversation history...");
  try {
    const result = await api(`/api/conversations/${encodeURIComponent(requestedId)}/messages`, {}, true);
    if (generation !== requestGeneration || conversationId !== requestedId) return;
    chatMessages.replaceChildren();
    chatIntro.classList.remove("hidden");
    for (const message of (result.messages || [])) {
      addMessage(message.role === "user" ? "user" : "assistant", message.content || "");
    }
    status("chat-status", "Conversation history loaded.");
  } catch (error) {
    if (generation === requestGeneration) status("chat-status", `History failed: ${error.message}`);
  }
}

// Navigation and authentication
for (const button of document.querySelectorAll(".nav-item")) {
  button.addEventListener("click", () => switchPanel(button.dataset.panel));
}
for (const button of document.querySelectorAll("[data-question]")) {
  button.addEventListener("click", () => void ask(button.dataset.question));
}
el("sidebar-auth").addEventListener("click", () => openAuth("login"));
el("auth-open").addEventListener("click", () => openAuth("login"));
el("auth-close").addEventListener("click", closeAuth);
el("auth-modal").addEventListener("click", event => {
  if (event.target === el("auth-modal")) closeAuth();
});
document.addEventListener("keydown", event => {
  if (el("auth-modal").classList.contains("hidden")) return;
  if (event.key === "Escape") { closeAuth(); return; }
  if (event.key === "Tab") {
    const controls = Array.from(el("auth-modal").querySelectorAll("button:not([disabled]), input:not([disabled])"))
      .filter(item => item.getClientRects().length > 0);
    if (!controls.length) return;
    if (event.shiftKey && document.activeElement === controls[0]) {
      event.preventDefault(); controls[controls.length - 1].focus();
    } else if (!event.shiftKey && document.activeElement === controls[controls.length - 1]) {
      event.preventDefault(); controls[0].focus();
    }
  }
});
el("show-login").addEventListener("click", () => switchAuth("login"));
el("show-signup").addEventListener("click", () => switchAuth("signup"));
el("logout").addEventListener("click", () => signOut("Logged out. Guest mode is ready."));

el("login-form").addEventListener("submit", async event => {
  event.preventDefault();
  const button = event.currentTarget.querySelector('button[type="submit"]');
  button.disabled = true;
  status("login-status", "Signing in...");
  try {
    await signIn(el("email").value.trim(), el("password").value);
    el("password").value = "";
  } catch (error) { status("login-status", error.message); }
  finally { button.disabled = false; }
});

el("signup-form").addEventListener("submit", async event => {
  event.preventDefault();
  const email = el("signup-email").value.trim();
  const password = el("signup-password").value;
  if (password !== el("signup-confirm").value) {
    status("login-status", "Passwords do not match."); return;
  }
  if (password.length < 12 || password.length > 128) {
    status("login-status", "Password must contain 12–128 characters."); return;
  }
  const button = event.currentTarget.querySelector('button[type="submit"]');
  button.disabled = true;
  status("login-status", "Creating your account...");
  let registered = false;
  try {
    await api("/api/auth/register", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({email, password})
    });
    registered = true;
    await signIn(email, password);
    el("signup-form").reset();
    status("chat-status", "Account created. Private workspace ready.");
  } catch (error) {
    if (registered) {
      switchAuth("login");
      el("email").value = email;
      status("login-status", "Account created, but automatic login failed. Please sign in.");
    } else status("login-status", error.message);
  } finally { button.disabled = false; }
});

el("chat-form").addEventListener("submit", event => {
  event.preventDefault(); void ask(questionInput.value);
});
el("new-chat").addEventListener("click", async () => {
  if (chatBusy) return;
  if (isPrivate()) {
    generation += 1;
    resetChatUI();
    status("chat-status", "New private conversation. Previous conversations remain saved.");
  } else {
    try {
      await api("/api/guest/new-chat", {method: "POST"});
      generation += 1;
      resetChatUI();
      status("chat-status", "New guest conversation started. Uploaded documents retained.");
    } catch (error) { status("chat-status", error.message); }
  }
});
el("load-history").addEventListener("click", () => void loadConversationHistory());

el("upload-form").addEventListener("submit", async event => {
  event.preventDefault();
  const file = el("document-file").files[0];
  if (!file) return;
  if (file.size > 10 * 1024 * 1024) {
    status("upload-status", "Maximum file size is 10 MB."); return;
  }
  const requestGeneration = generation;
  const privateMode = isPrivate();
  const button = el("upload-button");
  button.disabled = true;
  status("upload-status", "Uploading document...");
  try {
    const form = new FormData();
    form.append("file", file);
    const result = await api(privateMode ? "/api/local/upload" : "/api/guest/upload", {
      method: "POST", body: form
    }, privateMode);
    if (requestGeneration !== generation) return;
    if (privateMode) privateUploads.push({title: result.filename || file.name});
    status("upload-status", `Uploaded ${result.filename || file.name} (${result.chunks ?? "?"} chunks).`);
    el("document-file").value = "";
    await loadDocuments();
  } catch (error) {
    if (requestGeneration === generation) status("upload-status", `Upload failed: ${error.message}`);
  } finally { button.disabled = false; }
});

el("search-form").addEventListener("submit", async event => {
  event.preventDefault();
  const query = el("search-query").value.trim();
  if (!query) return;
  const requestGeneration = generation;
  const privateMode = isPrivate();
  const results = el("search-results");
  results.textContent = "Searching...";
  const button = event.currentTarget.querySelector('button[type="submit"]');
  button.disabled = true;
  try {
    const params = new URLSearchParams({q: query});
    if (privateMode) params.set("top_k", "5");
    const data = await api(`${privateMode ? "/api/local/search" : "/api/guest/search"}?${params}`, {}, privateMode);
    if (requestGeneration !== generation) return;
    results.replaceChildren();
    if (!data.matches?.length) { results.textContent = "No matching documents found."; return; }
    data.matches.forEach(match => results.append(documentRow(
      match.title || match.metadata?.title || "Document",
      privateMode ? `Similarity: ${Number(match.score ?? 0).toFixed(3)}` : "Guest document",
      match.text || ""
    )));
  } catch (error) {
    if (requestGeneration === generation) results.textContent = `Search failed: ${error.message}`;
  } finally { button.disabled = false; }
});
el("refresh-documents").addEventListener("click", () => void loadDocuments());

async function initialize() {
  applyMode();
  try { await api("/api/guest/session"); guestReady = true; }
  catch (error) { status("chat-status", `Guest session unavailable: ${error.message}`); }
  const params = new URLSearchParams(window.location.search);
  if (params.get("auth") === "signup" || params.get("auth") === "login") {
    openAuth(params.get("auth"));
  }
}
void initialize();
