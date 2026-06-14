import { useEffect, useState } from "react";
import { Document, Page } from "react-pdf";
import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";
import "./PdfViewer.css";

export default function PdfViewer({ url, page, label, onClose }) {
  const [numPages, setNumPages] = useState(null);
  const [currentPage, setCurrentPage] = useState(page);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setCurrentPage(page);
  }, [page, url]);

  const onDocumentLoad = ({ numPages: total }) => {
    setNumPages(total);
    setLoading(false);
    setError(null);
  };

  const onDocumentError = (err) => {
    setLoading(false);
    setError(err?.message || "Impossible de charger le PDF.");
  };

  return (
    <aside className="pdf-panel">
      <div className="pdf-panel__header">
        <p className="pdf-panel__title" title={label}>
          {label}
        </p>
        <div className="pdf-panel__nav">
          <button
            type="button"
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            disabled={currentPage <= 1}
            aria-label="Page précédente"
          >
            ‹
          </button>
          <span className="pdf-panel__page-info">
            {currentPage}
            {numPages ? ` / ${numPages}` : ""}
          </span>
          <button
            type="button"
            onClick={() => setCurrentPage((p) => Math.min(numPages || p, p + 1))}
            disabled={numPages !== null && currentPage >= numPages}
            aria-label="Page suivante"
          >
            ›
          </button>
          <button type="button" onClick={onClose} aria-label="Fermer le PDF">
            ✕
          </button>
        </div>
      </div>

      <div className="pdf-panel__content">
        {loading && !error && (
          <p className="pdf-panel__status">Chargement du document…</p>
        )}
        {error && <p className="pdf-panel__status pdf-panel__status--error">{error}</p>}
        <Document
          file={url}
          onLoadSuccess={onDocumentLoad}
          onLoadError={onDocumentError}
          loading=""
        >
          {!error && (
            <Page
              pageNumber={currentPage}
              width={Math.min(window.innerWidth * 0.42, 560)}
              renderTextLayer
              renderAnnotationLayer
            />
          )}
        </Document>
      </div>
    </aside>
  );
}
