"use client";

import { useState } from "react";
import { SessionLink } from "@/components/SessionLink";
import { apiFetch } from "@/lib/api";

type SessionResponse = {
  session_id: string;
  title: string;
  child_name: string;
  child_age: number;
  school_level: string;
};

type ExtractGoalsResponse = {
  source_language: "de" | "en" | "unknown";
  raw_excerpt: string;
  proposed_learning_goals: string[];
};

type SummaryResponse = {
  german_summary: string;
  english_summary: string;
};

type CueCard = { front: string; back: string; topic: string };
type WrittenQuestion = { prompt: string };
type MCQQuestion = { id: number; question: string; options: string[]; correct_option_index?: number; explanation?: string };

export default function HomePage() {
  const [title, setTitle] = useState("Biology chapter");
  const [childName, setChildName] = useState("Camille");
  const [childAge, setChildAge] = useState(13);
  const [schoolLevel, setSchoolLevel] = useState("Secondary school");
  const [session, setSession] = useState<SessionResponse | null>(null);
  const [files, setFiles] = useState<FileList | null>(null);
  const [goals, setGoals] = useState<string[]>([]);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [cueCards, setCueCards] = useState<CueCard[]>([]);
  const [writtenQuestions, setWrittenQuestions] = useState<WrittenQuestion[]>([]);
  const [parentQuiz, setParentQuiz] = useState<MCQQuestion[]>([]);
  const [status, setStatus] = useState<string>("");

  async function createSession() {
    setStatus("Creating session...");
    const created = await apiFetch<SessionResponse>("/api/sessions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, child_name: childName, child_age: childAge, school_level: schoolLevel }),
    });
    setSession(created);
    setStatus("Session created.");
  }

  async function uploadFiles() {
    if (!session || !files?.length) return;
    const formData = new FormData();
    Array.from(files).forEach((file) => formData.append("files", file));

    setStatus("Uploading files and extracting text...");
    await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"}/api/sessions/${session.session_id}/upload`, {
      method: "POST",
      body: formData,
    });
    setStatus("Files uploaded.");
  }

  async function extractGoals() {
    if (!session) return;
    setStatus("Extracting learning goals...");
    const data = await apiFetch<ExtractGoalsResponse>(`/api/sessions/${session.session_id}/extract-goals`, { method: "POST" });
    setGoals(data.proposed_learning_goals);
    setStatus(`Detected language: ${data.source_language}`);
  }

  async function saveGoals() {
    if (!session) return;
    setStatus("Saving goals...");
    await apiFetch(`/api/sessions/${session.session_id}/goals`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ goals }),
    });
    setStatus("Goals saved.");
  }

  async function generateAll() {
    if (!session) return;
    setStatus("Generating summaries, cue cards, questions, and quiz...");
    const [summaryData, cueData, writtenData, mcqData] = await Promise.all([
      apiFetch<SummaryResponse>(`/api/sessions/${session.session_id}/generate-summary`, { method: "POST" }),
      apiFetch<{ cue_cards: CueCard[] }>(`/api/sessions/${session.session_id}/generate-cue-cards`, { method: "POST" }),
      apiFetch<{ questions: WrittenQuestion[] }>(`/api/sessions/${session.session_id}/generate-written-questions`, { method: "POST" }),
      apiFetch<{ questions: MCQQuestion[] }>(`/api/sessions/${session.session_id}/generate-mcq`, { method: "POST" }),
    ]);
    setSummary(summaryData);
    setCueCards(cueData.cue_cards);
    setWrittenQuestions(writtenData.questions);
    setParentQuiz(mcqData.questions);
    setStatus("Content generated.");
  }

  return (
    <main className="page">
      <div className="topbar">
        <div>
          <h1>School Helper</h1>
          <p className="muted">Create study material for your child and share it on iPhone or WhatsApp.</p>
        </div>
        <span className="badge">Starter MVP</span>
      </div>

      <div className="card grid grid-2">
        <div>
          <label>Session title</label>
          <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} />
        </div>
        <div>
          <label>Child name</label>
          <input className="input" value={childName} onChange={(e) => setChildName(e.target.value)} />
        </div>
        <div>
          <label>Age</label>
          <input className="input" type="number" value={childAge} onChange={(e) => setChildAge(Number(e.target.value))} />
        </div>
        <div>
          <label>School level</label>
          <input className="input" value={schoolLevel} onChange={(e) => setSchoolLevel(e.target.value)} />
        </div>
      </div>

      <div className="card">
        <button className="button" onClick={createSession}>1. Create session</button>
        {session && <p className="muted">Session ID: {session.session_id}</p>}
      </div>

      <div className="card">
        <h2>2. Upload files</h2>
        <input type="file" multiple accept=".pdf,.txt,.md,.png,.jpg,.jpeg,.webp" onChange={(e) => setFiles(e.target.files)} />
        <div style={{ marginTop: 12 }}>
          <button className="button" onClick={uploadFiles} disabled={!session}>Upload and extract text</button>
        </div>
      </div>

      <div className="card">
        <h2>3. Learning goals</h2>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 12 }}>
          <button className="button" onClick={extractGoals} disabled={!session}>Extract goals</button>
          <button className="button secondary" onClick={saveGoals} disabled={!session || goals.length === 0}>Save goals</button>
        </div>
        {goals.map((goal, index) => (
          <textarea
            key={index}
            className="textarea"
            style={{ marginBottom: 8 }}
            value={goal}
            onChange={(e) => {
              const next = [...goals];
              next[index] = e.target.value;
              setGoals(next);
            }}
          />
        ))}
      </div>

      <div className="card">
        <h2>4. Generate study content</h2>
        <button className="button" onClick={generateAll} disabled={!session || goals.length === 0}>Generate everything</button>
      </div>

      {summary && (
        <div className="grid grid-2">
          <div className="card">
            <h3>Parent summary — German</h3>
            <p>{summary.german_summary}</p>
          </div>
          <div className="card">
            <h3>Parent summary — English</h3>
            <p>{summary.english_summary}</p>
          </div>
        </div>
      )}

      {cueCards.length > 0 && (
        <div className="card">
          <h3>Cue cards in German</h3>
          <ul className="list">
            {cueCards.map((card, index) => (
              <li key={index}><strong>{card.front}</strong> — {card.back}</li>
            ))}
          </ul>
        </div>
      )}

      {writtenQuestions.length > 0 && (
        <div className="card">
          <h3>Written questions</h3>
          <ol className="list">
            {writtenQuestions.map((question, index) => (
              <li key={index}>{question.prompt}</li>
            ))}
          </ol>
        </div>
      )}

      {parentQuiz.length > 0 && (
        <div className="card">
          <h3>Parent quiz review</h3>
          {parentQuiz.map((question) => (
            <div key={question.id} className="option" style={{ marginBottom: 12 }}>
              <p><strong>{question.question}</strong></p>
              <ol className="list">
                {question.options.map((option, idx) => (
                  <li key={idx}>{option}</li>
                ))}
              </ol>
              <p><strong>Correct option:</strong> {(question.correct_option_index ?? 0) + 1}</p>
              <p className="muted">{question.explanation}</p>
            </div>
          ))}
        </div>
      )}

      {session && <SessionLink sessionId={session.session_id} />}

      <div className="card">
        <strong>Status:</strong> {status || "Ready"}
      </div>
    </main>
  );
}
