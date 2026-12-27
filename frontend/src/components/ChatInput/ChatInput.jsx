
import { useState } from "react";
import "./ChatInput.css";

function ChatInput({ onSend, onStop, isStreaming }) {
  const [question, setQuestion] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    if (!question.trim() || isStreaming) return;

    onSend(question);
    setQuestion("");
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSubmit(event);
    }
  }

  return (
    <form className="chat-input-container" onSubmit={handleSubmit}>
      <div className="chat-input-box">
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask anything about banking policies..."
          rows={1}
          disabled={isStreaming}
          aria-label="Your question"
        />

        <div className="chat-input-footer">
          <span className="input-hint">
            Enter to send · Shift + Enter for a new line
          </span>

          {isStreaming ? (
            <button
              type="button"
              className="stop-button"
              onClick={onStop}
              aria-label="Stop generating"
            >
              <span className="stop-icon" />
              Stop
            </button>
          ) : (
            <button
              type="submit"
              className="send-button"
              disabled={!question.trim()}
              aria-label="Send message"
            >
              ↑
            </button>
          )}
        </div>
      </div>

      <p className="chat-disclaimer">
        FinBase AI uses official policy documents. Always verify important
        financial decisions against the original documents.
      </p>
    </form>
  );
}

export default ChatInput;
