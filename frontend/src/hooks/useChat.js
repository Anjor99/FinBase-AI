
import { useCallback, useRef, useState } from "react";
import { streamChat } from "../api/endpoints/chat";

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState(null);

  const controllerRef = useRef(null);
  const activeRequestRef = useRef(null);

  const sendMessage = useCallback(async (question, domain = null) => {
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || controllerRef.current) return;

    const requestId = crypto.randomUUID();
    const assistantId = crypto.randomUUID();
    const controller = new AbortController();

    controllerRef.current = controller;
    activeRequestRef.current = requestId;

    setError(null);
    setIsStreaming(true);

    setMessages((current) => [
      ...current,
      {
        id: crypto.randomUUID(),
        role: "user",
        content: trimmedQuestion,
      },
      {
        id: assistantId,
        role: "assistant",
        content: "",
        sources: [],
        status: "streaming",
      },
    ]);

    const updateAssistant = (updater) => {
      if (activeRequestRef.current !== requestId) return;

      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId
            ? updater(message)
            : message
        )
      );
    };

    try {
      await streamChat({
        question: trimmedQuestion,
        domain,
        signal: controller.signal,

        onSources: (sources) => {
          updateAssistant((message) => ({
            ...message,
            sources: sources ?? [],
          }));
        },

        onToken: (token) => {
          updateAssistant((message) => ({
            ...message,
            content: message.content + token,
          }));
        },

        onDone: () => {
          updateAssistant((message) => ({
            ...message,
            status: "completed",
          }));
        },

        onError: (message) => {
          setError(message);
        },
      });

      updateAssistant((message) => ({
        ...message,
        status: message.status === "streaming"
          ? "completed"
          : message.status,
      }));
    } catch (err) {
      if (err.name !== "AbortError") {
        setError(err.message || "Something went wrong.");

        updateAssistant((message) => ({
          ...message,
          status: "error",
          content: message.content || "Sorry, I couldn't generate an answer. Please try again.",
        }));
      }
    } finally {
      if (activeRequestRef.current === requestId) {
        controllerRef.current = null;
        activeRequestRef.current = null;
        setIsStreaming(false);
      }
    }
  }, []);

  const stopGeneration = useCallback(() => {
    if (!controllerRef.current) return;

    const requestId = activeRequestRef.current;

    controllerRef.current.abort();
    controllerRef.current = null;
    activeRequestRef.current = null;

    setMessages((current) =>
      current.map((message) =>
        message.status === "streaming"
          ? { ...message, status: "stopped" }
          : message
      )
    );

    setIsStreaming(false);
    setError(null);
  }, []);

  const clearConversation = useCallback(() => {
    if (controllerRef.current) {
      controllerRef.current.abort();
    }

    controllerRef.current = null;
    activeRequestRef.current = null;

    setMessages([]);
    setError(null);
    setIsStreaming(false);
  }, []);

  return {
    messages,
    isStreaming,
    error,
    sendMessage,
    stopGeneration,
    clearConversation,
  };
}
