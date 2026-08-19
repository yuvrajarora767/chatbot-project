const form = document.querySelector('#chat-form');
const input = document.querySelector('#message-input');
const messages = document.querySelector('#messages');
const count = document.querySelector('#message-count');
const newChat = document.querySelector('#new-chat');
const statusLabel = document.querySelector('#status-label');
const statusDot = document.querySelector('#status-dot');
let messageCount = 1;
const welcomeMessage = '<article class="message bot-message"><div class="avatar">N</div><div><p class="message-meta">NOVA / NOW</p><p class="message-copy">Hello. I am Nova. What would you like to talk about?</p></div></article>';

function addMessage(text, role, meta) {
  const article = document.createElement('article');
  article.className = `message ${role}-message`;
  const avatar = role === 'bot' ? 'N' : 'YOU';
  article.innerHTML = `<div class="avatar">${avatar}</div><div><p class="message-meta">${meta}</p><p class="message-copy"></p></div>`;
  article.querySelector('.message-copy').textContent = text;
  messages.appendChild(article);
  messages.scrollTop = messages.scrollHeight;
  messageCount += 1;
  count.textContent = `${String(messageCount).padStart(2, '0')} MESSAGES`;
}

async function sendMessage(event) {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addMessage(message, 'user', 'YOU / NOW');
  input.value = '';
  input.disabled = true;

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Unable to reach Nova.');
    addMessage(data.reply, 'bot', `NOVA / ${data.engine.toUpperCase()}`);
  } catch (error) {
    addMessage(error.message, 'bot', 'NOVA / ERROR');
  } finally {
    input.disabled = false;
    input.focus();
  }
}

form.addEventListener('submit', sendMessage);
newChat.addEventListener('click', () => {
  messages.innerHTML = welcomeMessage;
  messageCount = 1;
  count.textContent = '01 MESSAGE';
  input.value = '';
  input.focus();
});

document.querySelectorAll('.prompt').forEach((button) => {
  button.addEventListener('click', () => {
    input.value = button.dataset.prompt;
    input.focus();
  });
});

fetch('/api/health')
  .then((response) => response.json())
  .then((data) => {
    statusLabel.textContent = data.chatterbot ? 'ONLINE / CHATTERBOT' : 'ONLINE / FALLBACK';
  })
  .catch(() => {
    statusLabel.textContent = 'OFFLINE / RETRY';
    statusDot.classList.add('offline');
  });
