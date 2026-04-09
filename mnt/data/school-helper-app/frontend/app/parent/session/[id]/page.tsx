import { apiFetch } from "@/lib/api";

export default async function ParentSessionPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const answers = await apiFetch<{ questions: Array<{ id: number; question: string; options: string[]; correct_option_index: number; explanation: string }> }>(`/api/parent/sessions/${id}/answers`);

  return (
    <main className="page">
      <div className="card">
        <h1>Parent review</h1>
        <p className="muted">This page shows answer keys and explanations.</p>
      </div>
      {answers.questions.map((question) => (
        <div key={question.id} className="card">
          <p><strong>{question.question}</strong></p>
          <ol className="list">
            {question.options.map((option, index) => (
              <li key={index}>{option}</li>
            ))}
          </ol>
          <p><strong>Correct option:</strong> {question.correct_option_index + 1}</p>
          <p>{question.explanation}</p>
        </div>
      ))}
    </main>
  );
}
