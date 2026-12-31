import React, { useEffect, useRef, useState } from 'react';
import { Bot, MessageSquare, Send, Sparkles, Trash2, X } from 'lucide-react';
import { getAIStatus, sendChatMessage } from '../services/api.js';
import { STARTER_PROMPTS } from '../data/fallbackData.js';

const SESSION_KEY = 'portfolio_ai_session_id';

function getOrCreateSessionId() {
  try {
    let existing = window.sessionStorage.getItem(SESSION_KEY);
    if (!existing) {
      existing = `sess_${Date.now()}_${Math.random().toString(36).slice(2, 9)}`;
      window.sessionStorage.setItem(SESSION_KEY, existing);
    }
    return existing;
  } catch {
    return `sess_${Date.now()}`;
  }
}

function renderInlineMarkdown(text, keyPrefix) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    const key = `${keyPrefix}_${idx}`;
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={key}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return <code key={key}>{part.slice(1, -1)}</code>;
    }
    return <React.Fragment key={key}>{part}</React.Fragment>;
  });
}

function SafeMarkdownMessage({ content }) {
  const lines = String(content || '').split('\n');
  const blocks = [];
  let bullets = [];

  const flushBullets = (idx) => {
    if (bullets.length > 0) {
      blocks.push(
        <ul key={`ul_${idx}`} className="chat-msg__bullets">
          {bullets.map((item, bIdx) => (
            <li key={`li_${idx}_${bIdx}`}>{renderInlineMarkdown(item, `b_${idx}_${bIdx}`)}</li>
          ))}
        </ul>
      );
      bullets = [];
    }
  };

  lines.forEach((rawLine, idx) => {
    const line = rawLine.trim();
    if (!line) {
      flushBullets(idx);
      return;
    }
    const bulletMatch = line.match(/^(?:[-*•]|\d+\.)\s+(.*)$/);
    if (bulletMatch) {
      bullets.push(bulletMatch[1]);
    } else {
      flushBullets(idx);
      blocks.push(
        <p key={`p_${idx}`} style={{ marginBottom: idx < lines.length - 1 ? '0.35rem' : 0 }}>
          {renderInlineMarkdown(line, `p_${idx}`)}
        </p>
      );
    }
  });
  flushBullets(lines.length);

  return <>{blocks}</>;
}

const WELCOME_MESSAGE = {
  role: 'assistant',
  synthetic: true,
  content:
    "Hi! I'm **Vinothini's Portfolio AI Assistant**. Ask me about Village Fresh, the Stackly internship, BIXOO optimization, tech stack, education, certifications, or how to get in touch.",
};

export default function AIChatWidget() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [suggestions, setSuggestions] = useState(STARTER_PROMPTS);
  const [meta, setMeta] = useState({ provider: 'demo', model: 'fallback', demo: true });
  const endRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    let active = true;
    getAIStatus()
      .then((status) => {
        if (!active || !status) return;
        setMeta({
          provider: status.active_provider || 'demo',
          model: status.model || 'demo-local',
          demo: Boolean(status.demo_mode),
        });
      })
      .catch(() => {
        if (!active) return;
        setMeta({ provider: 'offline', model: 'local-fallback', demo: true });
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (open) {
      endRef.current?.scrollIntoView({ behavior: 'smooth' });
      window.setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [open, messages, loading]);

  const handleSend = async (textOverride) => {
    const text = (textOverride ?? input).trim();
    if (!text || loading) return;

    const userMsg = { role: 'user', content: text };
    const historyPayload = messages
      .filter((m) => !m.synthetic)
      .slice(-8)
      .map(({ role, content }) => ({ role, content }));
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const response = await sendChatMessage({
        message: text,
        session_id: getOrCreateSessionId(),
        history: historyPayload,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: response?.reply || 'No response received from the AI service.',
        },
      ]);

      if (response) {
        setMeta({
          provider: response.provider || meta.provider,
          model: response.model || meta.model,
          demo: Boolean(response.demo_mode),
        });
        if (Array.isArray(response.suggested_prompts) && response.suggested_prompts.length > 0) {
          setSuggestions(response.suggested_prompts.slice(0, 3));
        }
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          synthetic: true,
          content: `**Offline Notice:** Couldn't reach the backend AI endpoint right now (${
            err?.message || 'network error'
          }). You can still explore all portfolio sections above or start the FastAPI server to chat live.`,
        },
      ]);
      setMeta((prev) => ({ ...prev, provider: 'offline', demo: true }));
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setMessages([WELCOME_MESSAGE]);
    setSuggestions(STARTER_PROMPTS);
    try {
      window.sessionStorage.removeItem(SESSION_KEY);
    } catch {
      // ignore
    }
  };

  return (
    <>
      {open ? (
        <section className="chat-drawer" aria-label="Portfolio AI Assistant">
          <div className="chat-drawer__header">
            <div className="chat-drawer__title-group">
              <div className="chat-drawer__avatar" aria-hidden="true">
                <Bot size={18} />
              </div>
              <div style={{ minWidth: 0 }}>
                <div className="chat-drawer__title">Portfolio AI</div>
                <div className="chat-drawer__meta">
                  <Sparkles size={11} color="#22d3ee" />
                  <span>
                    {meta.provider}
                    {meta.demo ? ' · demo' : ''}
                  </span>
                </div>
              </div>
            </div>
            <div className="chat-drawer__header-actions">
              <button
                type="button"
                className="chat-icon-btn"
                onClick={handleClear}
                title="Clear conversation"
                aria-label="Clear conversation"
              >
                <Trash2 size={15} />
              </button>
              <button
                type="button"
                className="chat-icon-btn"
                onClick={() => setOpen(false)}
                title="Close chat"
                aria-label="Close chat"
              >
                <X size={17} />
              </button>
            </div>
          </div>

          <div className="chat-drawer__messages" role="log" aria-live="polite">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`chat-msg ${
                  msg.role === 'user' ? 'chat-msg--user' : 'chat-msg--assistant'
                }`}
              >
                {msg.role === 'assistant' ? (
                  <SafeMarkdownMessage content={msg.content} />
                ) : (
                  msg.content
                )}
              </div>
            ))}

            {loading ? (
              <div className="chat-msg chat-msg--assistant" aria-label="AI is typing">
                <div className="chat-typing">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            ) : null}
            <div ref={endRef} />
          </div>

          {!loading && suggestions.length > 0 ? (
            <div className="chat-suggestions">
              {suggestions.slice(0, 3).map((prompt, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="chat-suggestion-btn"
                  onClick={() => handleSend(prompt)}
                >
                  {prompt}
                </button>
              ))}
            </div>
          ) : null}

          <form
            className="chat-drawer__form"
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
          >
            <input
              ref={inputRef}
              type="text"
              className="chat-drawer__input"
              placeholder="Ask about projects, skills, or roles..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              maxLength={1000}
              aria-label="Chat message"
            />
            <button
              type="submit"
              className="chat-send-btn"
              disabled={!input.trim() || loading}
              aria-label="Send message"
            >
              <Send size={16} />
            </button>
          </form>
        </section>
      ) : null}

      <button
        type="button"
        className="chat-fab"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        aria-label={open ? 'Close AI chat assistant' : 'Open AI chat assistant'}
      >
        <span className="chat-fab__icon" aria-hidden="true">
          {open ? <X size={19} /> : <MessageSquare size={19} />}
        </span>
        <span className="chat-fab__label">{open ? 'Close AI' : 'Ask AI'}</span>
      </button>
    </>
  );
}
