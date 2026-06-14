import { useState } from "react";

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState("");

  const submit = (e) => {
    e.preventDefault();
    const question = text.trim();
    if (!question || disabled) return;
    onSend(question);
    setText("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit(e);
    }
  };

  return (
    <div className="chat-input-area">
      <form className="chat-input-form" onSubmit={submit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Posez votre question juridique… (ex. : Quelles sont les causes du divorce ?)"
          rows={2}
          disabled={disabled}
          aria-label="Question juridique"
        />
        <button type="submit" className="btn-send" disabled={disabled || !text.trim()}>
          Envoyer
        </button>
      </form>
      <p className="chat-input-hint">
        Entrée pour envoyer · Maj+Entrée pour un retour à la ligne
      </p>
    </div>
  );
}
