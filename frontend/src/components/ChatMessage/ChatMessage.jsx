
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { getDocumentUrl } from "../../api/endpoints/documents";
import "./ChatMessage.css";

function ChatMessage({ message }) {
  const isUser = message.role === "user";

  const sourceMap = Object.fromEntries(
    (message.sources || []).map((source) => [
      source.id,
      source,
    ])
  );

  function handleCitationClick(sourceId) {
    const source = sourceMap[sourceId];

    if (!source?.document || !source?.page) return;

    const url = getDocumentUrl(source.document, source.page);

    window.open(url, "_blank", "noopener,noreferrer");
  }

  return (
    <article className={`chat-message ${isUser ? "user-message" : "assistant-message"}`}>
      {!isUser && (
        <div className="message-avatar">
          <span>F</span>
        </div>
      )}

      <div className="message-content-wrapper">
        <div className="message-author">
          {isUser ? "You" : "FinBase AI"}

          {!isUser && message.status === "streaming" && (
            <span className="message-streaming-label">Generating</span>
          )}
        </div>

        <div className="message-content">
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <>
              {message.content ? (
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  components={{
                    a: ({ href, children, ...props }) => {
                      if (href?.startsWith("#source-")) {
                        const sourceId = href.replace("#source-", "");

                        return (
                          <button
                            type="button"
                            className="citation-link"
                            onClick={() => handleCitationClick(sourceId)}
                            title={`Open source ${sourceId}`}
                          >
                            {children}
                          </button>
                        );
                      }

                      return (
                        <a
                          href={href}
                          target="_blank"
                          rel="noopener noreferrer"
                          {...props}
                        >
                          {children}
                        </a>
                      );
                    },
                  }}
                >
                  {message.content.replace(
                    /\[(S\d+)\]/g,
                    "[$1](#source-$1)"
                  )}
                </ReactMarkdown>
              ) : message.status === "streaming" ? (
                <div className="typing-indicator">
                  <span />
                  <span />
                  <span />
                </div>
              ) : null}
            </>
          )}

          {!isUser && message.status === "stopped" && (
            <div className="message-status">Generation stopped.</div>
          )}

          {!isUser && message.status === "error" && (
            <div className="message-status message-status-error">
              Generation failed.
            </div>
          )}
        </div>

        {!isUser && message.sources?.length > 0 && (
          <div className="message-sources">
            <span className="sources-label">Sources</span>

            {message.sources.map((source) => (
              <button
                key={source.id}
                className="source-chip"
                onClick={() => handleCitationClick(source.id)}
                title={`${source.document}, page ${source.page}`}
                type="button"
              >
                {source.id} · Page {source.page}
              </button>
            ))}
          </div>
        )}
      </div>
    </article>
  );
}

export default ChatMessage;
