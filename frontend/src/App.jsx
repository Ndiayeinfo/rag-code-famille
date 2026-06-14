import { useCallback, useEffect, useRef, useState } from "react";
import { sendChat } from "./api/chat";
import ChatPanel from "./components/ChatPanel";
import PdfViewer from "./components/PdfViewer";
import "./App.css";

const STORAGE_KEY = "rag-code-famille-session";

const WELCOME = {
  id: "welcome",
  role: "assistant",
  content:
    "Bonjour. Je suis votre assistant juridique spécialisé dans le **Code de la Famille sénégalais**. Posez-moi une question en français — je répondrai en citant les articles de loi correspondants, avec un lien direct vers la page du document source.",
  sources: [],
  modele: null,
};

function loadSession() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return [WELCOME];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) && parsed.length > 0 ? parsed : [WELCOME];
  } catch {
    return [WELCOME];
  }
}

export default function App() {
  const [messages, setMessages] = useState(loadSession);
  const [loading, setLoading] = useState(false);
  const [pdfView, setPdfView] = useState(null);
  const idRef = useRef(
    Math.max(1, ...loadSession().map((m) => parseInt(m.id, 10) || 0))
  );

  useEffect(() => {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
  }, [messages]);

  const nextId = () => {
    idRef.current += 1;
    return String(idRef.current);
  };

  const handleSend = useCallback(async (question) => {
    const userMsg = { id: nextId(), role: "user", content: question };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const data = await sendChat(question);
      setMessages((prev) => [
        ...prev,
        {
          id: nextId(),
          role: "assistant",
          content: data.reponse,
          sources: data.sources || [],
          modele: data.modele,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: nextId(),
          role: "assistant",
          content: `Une erreur s'est produite : ${err.message}. Vérifiez que l'API backend est démarrée (port 8000).`,
          sources: [],
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleReset = () => {
    setMessages([WELCOME]);
    setPdfView(null);
    sessionStorage.removeItem(STORAGE_KEY);
  };

  const handleOpenSource = (source) => {
    setPdfView({
      url: source.lien_pdf.split("#")[0],
      page: source.page,
      label: `Art. ${source.id_article}${source.titre ? ` — ${source.titre}` : ""}`,
    });
  };

  const handleClosePdf = () => setPdfView(null);

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header__brand">
          <h1>Code de la Famille</h1>
          <p>Assistant juridique RAG — République du Sénégal</p>
        </div>
        <div className="app-header__actions">
          {pdfView && (
            <button type="button" className="btn btn-ghost" onClick={handleClosePdf}>
              ← Retour au chat
            </button>
          )}
          <button
            type="button"
            className="btn btn-ghost"
            onClick={handleReset}
            disabled={loading}
          >
            Nouvelle conversation
          </button>
        </div>
      </header>

      <div className={`app-body${pdfView ? " app-body--with-pdf" : ""}`}>
        <ChatPanel
          messages={messages}
          loading={loading}
          onSend={handleSend}
          onOpenSource={handleOpenSource}
        />
        {pdfView && (
          <PdfViewer
            url={pdfView.url}
            page={pdfView.page}
            label={pdfView.label}
            onClose={handleClosePdf}
          />
        )}
      </div>
    </div>
  );
}
