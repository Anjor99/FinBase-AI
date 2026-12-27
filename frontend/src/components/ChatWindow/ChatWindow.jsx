
import { useEffect, useRef } from "react";
import ChatMessage from "../ChatMessage/ChatMessage";
import "./ChatWindow.css";

const SUGGESTIONS = [
  {
    icon: "◈",
    title: "Savings accounts",
    question: "What are the requirements for opening a savings account?",
  },
  {
    icon: "₹",
    title: "Fixed deposits",
    question: "What are the terms and conditions for fixed deposits?",
  },
  {
    icon: "↗",
    title: "Payments",
    question: "What should I do if my UPI transaction fails?",
  },
  {
    icon: "▤",
    title: "Credit cards",
    question: "What are the charges and fees associated with credit cards?",
  },
];

function ChatWindow({ messages, isStreaming, onSuggestionClick }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages]);

  return (
    <div className="chat-window">
      {messages.length === 0 ? (
        <div className="welcome-screen">
          <div className="welcome-icon">✦</div>

          <span className="welcome-eyebrow">FINBASE INTELLIGENCE</span>

          <h1>How can I help you today?</h1>

          <p className="welcome-description">
            Get clear answers to banking policy questions,
            backed by information from official FinBase documents.
          </p>

          <div className="suggestion-grid">
            {SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion.title}
                className="suggestion-card"
                onClick={() => onSuggestionClick(suggestion.question)}
                disabled={isStreaming}
              >
                <span className="suggestion-icon">
                  {suggestion.icon}
                </span>

                <span className="suggestion-title">
                  {suggestion.title}
                </span>

                <span className="suggestion-question">
                  {suggestion.question}
                </span>

                <span className="suggestion-arrow">↗</span>
              </button>
            ))}
          </div>
        </div>
      ) : (
        <div className="conversation-list">
          {messages.map((message) => (
            <ChatMessage
              key={message.id}
              message={message}
            />
          ))}
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}

export default ChatWindow;
