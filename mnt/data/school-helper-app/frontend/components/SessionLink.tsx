"use client";

export function SessionLink({ sessionId }: { sessionId: string }) {
  const appUrl = process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000";
  const childUrl = `${appUrl}/child/session/${sessionId}`;
  const whatsappUrl = `https://wa.me/?text=${encodeURIComponent(`Study session ready: ${childUrl}`)}`;

  return (
    <div className="card">
      <h3>Share</h3>
      <p className="muted">Send the child study session by WhatsApp.</p>
      <p><strong>Child link:</strong> {childUrl}</p>
      <a className="button" href={whatsappUrl} target="_blank" rel="noreferrer">
        Share via WhatsApp
      </a>
    </div>
  );
}
