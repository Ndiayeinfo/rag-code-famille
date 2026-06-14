import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";
import LoadingIndicator from "./LoadingIndicator";
import "./ChatPanel.css";

export default function ChatPanel({ messages, loading, onSend, onOpenSource }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <section className="chat-panel">
      <div className="message-list">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} onOpenSource={onOpenSource} />
        ))}
        {loading && <LoadingIndicator />}
        <div ref={bottomRef} />
      </div>
      <ChatInput onSend={onSend} disabled={loading} />
    </section>
  );
}
