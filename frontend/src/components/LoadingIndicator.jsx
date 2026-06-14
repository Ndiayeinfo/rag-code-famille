export default function LoadingIndicator() {
  return (
    <div className="loading-indicator" role="status" aria-live="polite">
      <div className="loading-dots" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>
      <p>Recherche des articles et génération de la réponse…</p>
    </div>
  );
}
