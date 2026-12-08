const messagesFeed = document.getElementById("messagesFeed");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearChatBtn = document.getElementById("clearChatBtn");
const sampleShowcaseBtn = document.getElementById("sampleShowcaseBtn");
const statusDot = document.getElementById("statusDot");
const statusText = document.getElementById("statusText");
const studioSidebar = document.getElementById("studioSidebar");
const mobileMenuBtn = document.getElementById("mobileMenuBtn");

function scrollToBottom() {
  messagesFeed.scrollTop = messagesFeed.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function formatCategoryLabel(category) {
  if (!category) return "General";
  return category
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function appendUserMessage(text) {
  const row = document.createElement("div");
  row.className = "msg-row user";
  row.innerHTML = `
    <div class="msg-bubble user-bub">
      <p>${escapeHtml(text)}</p>
    </div>
    <div class="msg-avatar user-av" aria-hidden="true">You</div>
  `;
  messagesFeed.appendChild(row);
  scrollToBottom();
}

function appendTypingIndicator() {
  const row = document.createElement("div");
  row.className = "msg-row bot";
  row.id = "typingIndicator";
  row.innerHTML = `
    <div class="msg-avatar bot-av" aria-hidden="true">
      <img src="/static/assets/icon.png?v=3" alt="" />
    </div>
    <div class="msg-bubble bot-bub">
      <div class="typing-dots" aria-label="Agent is thinking">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  `;
  messagesFeed.appendChild(row);
  scrollToBottom();
}

function removeTypingIndicator() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

function appendBotMessage({ answer, category, confidence, is_fallback }) {
  const row = document.createElement("div");
  row.className = "msg-row bot";

  const badgeLabel = is_fallback ? "Support Fallback" : formatCategoryLabel(category);
  const confidencePct =
    typeof confidence === "number" ? `${Math.round(confidence * 100)}% match` : "";

  row.innerHTML = `
    <div class="msg-avatar bot-av" aria-hidden="true">
      <img src="/static/assets/icon.png?v=3" alt="" />
    </div>
    <div class="msg-bubble bot-bub">
      <div class="msg-meta">
        <strong>QueryCraft Agent</strong>
        <span class="meta-badge">${escapeHtml(badgeLabel)}</span>
        ${confidencePct ? `<span class="match-score">${escapeHtml(confidencePct)}</span>` : ""}
      </div>
      <p>${escapeHtml(answer)}</p>
    </div>
  `;

  messagesFeed.appendChild(row);
  scrollToBottom();
}

async function checkHealth() {
  try {
    const res = await fetch("/api/health");
    if (!res.ok) throw new Error("Health check failed");
    const data = await res.json();
    statusDot.classList.remove("offline");
    statusDot.classList.add("online");
    const count = typeof data.faq_count === "number" ? ` • ${data.faq_count} FAQs` : "";
    statusText.textContent = `Agent Ready${count}`;
  } catch (err) {
    statusDot.classList.remove("online");
    statusDot.classList.add("offline");
    statusText.textContent = "Server Offline";
  }
}

async function sendQuestion(questionText) {
  const trimmed = questionText.trim();
  if (!trimmed) return;

  appendUserMessage(trimmed);
  userInput.value = "";
  userInput.disabled = true;
  sendBtn.disabled = true;
  appendTypingIndicator();

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: trimmed }),
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const data = await response.json();
    removeTypingIndicator();
    appendBotMessage(data);
  } catch (error) {
    removeTypingIndicator();
    appendBotMessage({
      answer:
        "I couldn't reach the studio server right now. Please make sure uvicorn is running and try again.",
      category: "connection_error",
      confidence: 0,
      is_fallback: true,
    });
  } finally {
    userInput.disabled = false;
    sendBtn.disabled = false;
    userInput.focus();
  }
}

function resetChat() {
  messagesFeed.innerHTML = `
    <div class="msg-row bot">
      <div class="msg-avatar bot-av" aria-hidden="true">
        <img src="/static/assets/icon.png?v=3" alt="" />
      </div>
      <div class="msg-bubble bot-bub">
        <div class="msg-meta">
          <strong>QueryCraft Agent</strong>
          <span class="meta-badge">FrameCraft Studio</span>
        </div>
        <p>
          Assalam-o-Alaikum! I’m <strong>QueryCraft</strong>, the dedicated FAQ Agent for
          <strong>FrameCraft Studio</strong>. Ask me anything below — studio name, contact info,
          Lahore office location, creative team, male/female photographers, starting packages, or delivery times!
        </p>
      </div>
    </div>
  `;
  document.querySelectorAll(".topic-btn").forEach((btn, idx) => {
    btn.classList.toggle("active", idx === 0);
  });
  userInput.focus();
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuestion(userInput.value);
});

document.querySelectorAll(".chip-btn").forEach((chip) => {
  chip.addEventListener("click", () => {
    const query = chip.getAttribute("data-query");
    if (query) sendQuestion(query);
  });
});

document.querySelectorAll(".topic-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".topic-btn").forEach((item) => item.classList.remove("active"));
    btn.classList.add("active");
    if (studioSidebar) studioSidebar.classList.remove("open");
    const query = btn.getAttribute("data-query");
    if (query) sendQuestion(query);
  });
});

if (sampleShowcaseBtn) {
  sampleShowcaseBtn.addEventListener("click", () => {
    sendQuestion("What types of photography and videography do you specialize in?");
  });
}

if (mobileMenuBtn && studioSidebar) {
  mobileMenuBtn.addEventListener("click", () => {
    studioSidebar.classList.toggle("open");
  });
}

clearChatBtn.addEventListener("click", resetChat);

window.addEventListener("DOMContentLoaded", () => {
  checkHealth();
  userInput.focus();
});