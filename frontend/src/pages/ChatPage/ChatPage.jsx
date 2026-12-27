
import { useState } from "react";

import Navbar from "../../components/Navbar/Navbar";
import ChatWindow from "../../components/ChatWindow/ChatWindow";
import ChatInput from "../../components/ChatInput/ChatInput";
import DomainSelector from "../../components/DomainSelector/DomainSelector";

import { useChat } from "../../hooks/useChat";

import "./ChatPage.css";

function ChatPage() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [domain, setDomain] = useState("");

  const {
    messages,
    isStreaming,
    error,
    sendMessage,
    stopGeneration,
    clearConversation,
  } = useChat();

  function handleSend(question) {
    sendMessage(question, domain || null);
  }

  function handleNewChat() {
    clearConversation();
    setIsSidebarOpen(false);
  }

  return (
    <div className="app-layout">
      <aside className={`sidebar ${isSidebarOpen ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-icon">
            <span>F</span>
          </div>

          <div className="brand-text">
            <h2>FinBase AI</h2>
            <span>Banking Intelligence</span>
          </div>
        </div>

        <button
          className="new-chat-button"
          onClick={handleNewChat}
        >
          <span>+</span>
          New conversation
        </button>

        <div className="sidebar-section">
          <span className="sidebar-section-label">WORKSPACE</span>

          <button className="sidebar-item" onClick={handleNewChat}>
            <span className="sidebar-item-icon">◷</span>
            New conversation
          </button>

          <button className="sidebar-item" type="button">
            <span className="sidebar-item-icon">▤</span>
            Knowledge base
          </button>
        </div>

        <div className="sidebar-spacer" />

        <div className="sidebar-footer">
          <button className="sidebar-item" type="button">
            <span className="sidebar-item-icon">?</span>
            Help & support
          </button>

          <div className="sidebar-version">
            <span className="version-dot" />
            FinBase AI v0.1.0
          </div>
        </div>
      </aside>

      {isSidebarOpen && (
        <button
          className="sidebar-overlay"
          onClick={() => setIsSidebarOpen(false)}
          aria-label="Close sidebar"
        />
      )}

      <main className="main-layout">
        <Navbar
          onToggleSidebar={() => setIsSidebarOpen((open) => !open)}
          isSidebarOpen={isSidebarOpen}
        />

        <section className="chat-workspace">
          <div className="chat-toolbar">
            <DomainSelector
              value={domain}
              onChange={setDomain}
              disabled={isStreaming}
            />

            <button
              className="clear-chat-button"
              onClick={handleNewChat}
              disabled={messages.length === 0 || isStreaming}
            >
              <span>↻</span>
              New chat
            </button>
          </div>

          {error && (
            <div className="chat-error-banner" role="alert">
              {error}
            </div>
          )}

          <ChatWindow
            messages={messages}
            isStreaming={isStreaming}
            onSuggestionClick={handleSend}
          />

          <div className="chat-composer-area">
            <ChatInput
              onSend={handleSend}
              onStop={stopGeneration}
              isStreaming={isStreaming}
            />
          </div>
        </section>
      </main>
    </div>
  );
}

export default ChatPage;
