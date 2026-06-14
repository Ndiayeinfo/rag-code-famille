import ReactMarkdown from "react-markdown";
import SourceList from "./SourceList";

export default function MessageBubble({ message, onOpenSource }) {
  const isUser = message.role === "user";

  return (
    <div className={`message message--${message.role}`}>
      <div
        className={`message-bubble${message.isError ? " message-bubble--error" : ""}`}
      >
        {isUser ? (
          <p style={{ margin: 0 }}>{message.content}</p>
        ) : (
          <ReactMarkdown>{message.content}</ReactMarkdown>
        )}
        {!isUser && message.sources?.length > 0 && (
          <SourceList sources={message.sources} onOpen={onOpenSource} />
        )}
      </div>
      {!isUser && message.modele && (
        <span className="message-meta">Modèle : {message.modele}</span>
      )}
    </div>
  );
}
