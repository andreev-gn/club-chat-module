const API_BASE = window.__API_BASE__ || 'http://localhost:8000';
const TELEGRAM_USER_ID = Number(localStorage.getItem('telegram_user_id') || '0');

const roomSelect = document.getElementById('roomSelect');
const messagesNode = document.getElementById('messages');
const form = document.getElementById('messageForm');
const input = document.getElementById('messageInput');
const connectBtn = document.getElementById('connectBtn');
const userLabel = document.getElementById('userLabel');

let currentRoom = 'general';
let eventSource = null;

function renderMessage(message) {
  const item = document.createElement('article');
  item.className = 'msg';
  const source = message.source === 'telegram' ? 'telegram' : 'web';
  item.innerHTML = `<div><strong>${message.member_name}</strong> <span class="source">${source}</span></div>
    <div>${message.body}</div>
    <div class="meta">${new Date(message.created_at).toLocaleString()}</div>`;
  messagesNode.appendChild(item);
  messagesNode.scrollTop = messagesNode.scrollHeight;
}

async function loadRooms() {
  const res = await fetch(`${API_BASE}/api/v1/rooms`);
  const rooms = await res.json();
  roomSelect.innerHTML = rooms.map((r) => `<option value="${r.slug}">${r.title}</option>`).join('');
}

async function loadMessages() {
  const res = await fetch(`${API_BASE}/api/v1/messages?room_slug=${encodeURIComponent(currentRoom)}`);
  const messages = await res.json();
  messagesNode.innerHTML = '';
  messages.forEach(renderMessage);
}

function connectStream() {
  if (eventSource) eventSource.close();
  eventSource = new EventSource(`${API_BASE}/api/v1/stream?room_slug=${encodeURIComponent(currentRoom)}`);
  eventSource.addEventListener('message', (event) => {
    renderMessage(JSON.parse(event.data));
  });
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const body = input.value.trim();
  if (!body) return;
  if (!TELEGRAM_USER_ID) {
    alert('Для MVP установите telegram_user_id в localStorage');
    return;
  }
  await fetch(`${API_BASE}/api/v1/messages?telegram_user_id=${TELEGRAM_USER_ID}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ room_slug: currentRoom, body })
  });
  input.value = '';
});

roomSelect.addEventListener('change', async () => {
  currentRoom = roomSelect.value;
  await loadMessages();
  connectStream();
});

connectBtn.addEventListener('click', connectStream);

(async function init() {
  userLabel.textContent = TELEGRAM_USER_ID ? `telegram_user_id=${TELEGRAM_USER_ID}` : 'Не авторизован';
  await loadRooms();
  await loadMessages();
  connectStream();
})();
