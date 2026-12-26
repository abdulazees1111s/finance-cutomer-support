import { useState, useEffect, useRef } from "react";
import { resetChatSession, sendChatMessage } from "./services/api";

const SUGGESTED_QUESTIONS = [
  "What is the FD interest rate for senior citizens?",
  "When will a failed UPI transaction be reversed?",
  "What is the foreclosure charge if I close my personal loan within 18 months?",
  "Does FinBase provide a home loan with a 30-year tenure?",
];

const styles = {
  shell: {
    display: "flex",
    flexDirection: "column",
    height: "calc(100vh - 4rem)",
    maxWidth: 820,
    margin: "2rem auto",
    padding: "0 1rem",
    fontFamily: "system-ui, sans-serif",
    boxSizing: "border-box",
  },
  chatBox: {
    flex: 1,
    minHeight: 0,
    overflowY: "auto",
    overflowX: "hidden",
    overscrollBehavior: "contain",
    padding: "16px 20px",
    border: "1px solid #d9e1ec",
    borderRadius: 12,
    background: "#fff",
    scrollBehavior: "smooth",
  },
  message: {
    marginBottom: 16,
    overflowWrap: "anywhere",
  },
};

export default function App() {
  const [conversationId] = useState(() => `session_${Date.now()}`);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hello! Ask me anything about FinBase's Fixed Deposits, UPI, Credit Cards, Savings Accounts, Personal Loans, or KYC policies.",
      sources: [],
      grounded: true,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, error]);

  async function handleSend(textToSend) {
    const q = (textToSend ?? input).trim();
    if (!q || loading) return;

    setError("");
    setMessages((prev) => [...prev, { role: "user", text: q }]);
    setInput("");
    setLoading(true);

    try {
      const data = await sendChatMessage({ question: q, conversationId });
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          sources: data.sources || [],
          grounded: data.grounded,
          rewritten: data.rewritten_question,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleReset() {
    await resetChatSession(conversationId);
    setError("");
    setMessages([
      {
        role: "assistant",
        text: "Conversation reset. Ask a new question about FinBase policies.",
        sources: [],
        grounded: true,
      },
    ]);
  }

  return (
    <div style={styles.shell}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <div>
          <h1 style={{ margin: 0 }}>FinBase Support</h1>
          <small style={{ color: "#15803d" }}>Online · Grounded RAG Assistant</small>
        </div>
        <button onClick={handleReset} style={{ padding: "8px 12px", cursor: "pointer" }}>
          Reset Chat
        </button>
      </header>

      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 16 }}>
        {SUGGESTED_QUESTIONS.map((q) => (
          <button
            key={q}
            onClick={() => handleSend(q)}
            style={{
              padding: "6px 10px",
              borderRadius: 8,
              border: "1px solid #cbd5e1",
              background: "#f8fafc",
              cursor: "pointer",
            }}
          >
            {q}
          </button>
        ))}
      </div>

      <div style={styles.chatBox} role="log" aria-live="polite">
        {messages.map((m, idx) => (
          <div key={idx} style={styles.message}>
            <strong>{m.role === "user" ? "You" : "FinBase Assistant"}:</strong>
            <p style={{ margin: "6px 0", whiteSpace: "pre-wrap" }}>{m.text}</p>
            {m.role === "assistant" && !m.grounded && (
              <div style={{ color: "#b45309", fontSize: 13 }}>Not grounded in FinBase PDFs</div>
            )}
            {m.sources?.length > 0 && (
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 6 }}>
                {m.sources.map((s, i) => (
                  <span
                    key={i}
                    style={{
                      fontSize: 12,
                      background: "#eff6ff",
                      border: "1px solid #bfdbfe",
                      borderRadius: 6,
                      padding: "4px 8px",
                    }}
                  >
                    {s.document} · p.{s.page} · {s.section}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && <p style={{ color: "#64748b" }}>Retrieving policies and drafting answer...</p>}
        {error && <p style={{ color: "#dc2626" }}>{error}</p>}
        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        style={{ display: "flex", gap: 8, marginTop: 12 }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about FD rates, UPI reversals, loan foreclosure, or KYC..."
          style={{ flex: 1, padding: 12, borderRadius: 8, border: "1px solid #cbd5e1" }}
        />
        <button type="submit" disabled={loading} style={{ padding: "12px 20px", borderRadius: 8, cursor: "pointer" }}>
          Send
        </button>
      </form>
    </div>
  );
}