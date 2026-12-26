const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function sendChatMessage({ question, conversationId }) {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, conversation_id: conversationId }),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || "Failed to get response from FinBase Assistant.");
  }
  return data;
}

export async function resetChatSession(conversationId) {
  await fetch(`${API_BASE}/api/chat/reset/${conversationId}`, { method: "POST" });
}