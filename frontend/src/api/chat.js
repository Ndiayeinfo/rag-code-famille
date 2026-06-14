export async function sendChat(question, topK = 4) {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, top_k: topK }),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Erreur lors de la requête au serveur.");
  }

  return response.json();
}
