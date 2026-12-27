import { apiRequest } from "../client";

export async function streamChat({
  question,
  domain,
  onSources,
  onToken,
  onDone,
  onError,
  signal,
}) {
  const response = await apiRequest("/api/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
    body: JSON.stringify({ question, domain }),
    signal,
  });

  if (!response.body) {
    throw new Error("Streaming response body is unavailable.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";

  function processEvent(rawEvent) {
    if (!rawEvent.trim()) return;

    let eventName = "message";
    const dataLines = [];

    for (const line of rawEvent.split(/\r\n|\r|\n/)) {
      if (line.startsWith("event:")) {
        eventName = line.slice(6).trim();
      } else if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }

    if (!dataLines.length) return;

    const payload = JSON.parse(dataLines.join("\n"));

    switch (eventName) {
      case "sources":
        onSources?.(payload.sources);
        break;

      case "token":
        onToken?.(payload.content);
        break;

      case "done":
        onDone?.();
        break;

      case "error": {
        const message = payload.message || "Answer generation failed.";
        onError?.(message);
        throw new Error(message);
      }

      default:
        break;
    }
  }

  try {
    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split(/\r\n\r\n|\n\n|\r\r/);
      buffer = events.pop() ?? "";

      for (const event of events) {
        processEvent(event);
      }
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      processEvent(buffer);
    }
  } catch (error) {
    if (error.name !== "AbortError") {
      throw error;
    }
  } finally {
    reader.releaseLock();
  }
}