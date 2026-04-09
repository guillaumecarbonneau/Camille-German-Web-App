"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

type StudyView = {
  session_id: string;
  title: string;
  child_name: string;
  cue_cards: Array<{ front: string; back: string; topic: string }>;
  questions: Array<{ id: number; question: string; options: string[] }>;
  total_points: number;
};

type RewardsResponse = {
  total_points: number;
  rewards: Array<{ id: number; title: string; points_required: number; claimed: boolean }>;
};

export default function ChildSessionPage({ params }: { params: Promise<{ id: string }> }) {
  const [study, setStudy] = useState<StudyView | null>(null);
  const [rewards, setRewards] = useState<RewardsResponse | null>(null);
  const [answers, setAnswers] = useState<number[]>([]);
  const [result, setResult] = useState<{ score_percent: number; points_awarded: number } | null>(null);
  const [sessionId, setSessionId] = useState<string>("");

  useEffect(() => {
    async function load() {
      const resolved = await params;
      setSessionId(resolved.id);
      const [studyData, rewardsData] = await Promise.all([
        apiFetch<StudyView>(`/api/sessions/${resolved.id}/study`),
        apiFetch<RewardsResponse>(`/api/children/${resolved.id}/rewards`),
      ]);
      setStudy(studyData);
      setRewards(rewardsData);
      setAnswers(new Array(studyData.questions.length).fill(-1));
    }
    load();
  }, [params]);

  async function submitQuiz() {
    if (!sessionId) return;
    const response = await apiFetch<{ score_percent: number; points_awarded: number }>(`/api/sessions/${sessionId}/quiz-attempt`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers }),
    });
    setResult(response);
    const rewardsData = await apiFetch<RewardsResponse>(`/api/children/${sessionId}/rewards`);
    setRewards(rewardsData);
  }

  if (!study) {
    return <main className="page"><div className="card">Loading...</div></main>;
  }

  return (
    <main className="page">
      <div className="card">
        <h1>{study.title}</h1>
        <p className="muted">Hi {study.child_name}. Study your cards, then answer the quiz.</p>
        <p><strong>Total points:</strong> {rewards?.total_points ?? study.total_points}</p>
      </div>

      <div className="card">
        <h2>Cue cards</h2>
        {study.cue_cards.map((card, index) => (
          <details key={index} className="option" style={{ marginBottom: 10 }}>
            <summary><strong>{card.front}</strong></summary>
            <p>{card.back}</p>
          </details>
        ))}
      </div>

      <div className="card">
        <h2>Quiz</h2>
        {study.questions.map((question, qIndex) => (
          <div key={question.id} className="option" style={{ marginBottom: 12 }}>
            <p><strong>{qIndex + 1}. {question.question}</strong></p>
            <div className="options">
              {question.options.map((option, oIndex) => (
                <label key={oIndex}>
                  <input
                    type="radio"
                    name={`question-${question.id}`}
                    checked={answers[qIndex] === oIndex}
                    onChange={() => {
                      const next = [...answers];
                      next[qIndex] = oIndex;
                      setAnswers(next);
                    }}
                  /> {option}
                </label>
              ))}
            </div>
          </div>
        ))}
        <button className="button" onClick={submitQuiz}>Submit quiz</button>
        {result && <p style={{ marginTop: 12 }}><strong>Score:</strong> {result.score_percent}% — <strong>Points earned:</strong> {result.points_awarded}</p>}
      </div>

      <div className="card">
        <h2>Rewards</h2>
        <ul className="list">
          {rewards?.rewards.map((reward) => (
            <li key={reward.id}>{reward.title} — {reward.points_required} points {reward.claimed ? "(claimed)" : ""}</li>
          ))}
        </ul>
      </div>
    </main>
  );
}
