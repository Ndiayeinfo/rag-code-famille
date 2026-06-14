export default function SourceList({ sources, onOpen }) {
  return (
    <div className="sources">
      <p className="sources__title">Sources utilisées — cliquez pour ouvrir le PDF</p>
      {sources.map((source) => (
        <button
          key={`${source.id_article}-${source.page}`}
          type="button"
          className="source-card"
          onClick={() => onOpen(source)}
        >
          <div className="source-card__main">
            <div className="source-card__article">
              Art. {source.id_article}
              {source.titre ? ` — ${source.titre}` : ""}
            </div>
            <div className="source-card__meta">
              Page {source.page}
              {source.livre ? ` · ${source.livre}` : ""}
            </div>
          </div>
          <span className="source-card__score">{Math.round(source.score * 100)}%</span>
        </button>
      ))}
    </div>
  );
}
