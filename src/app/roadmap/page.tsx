"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Roadmap } from "@/lib/api";

export default function RoadmapPage() {
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [regenerating, setRegenerating] = useState(false);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const r = await api.getActiveRoadmap();
      setRoadmap(r);
    } catch (err) {
      setError(err instanceof Error ? err.message : "No roadmap yet");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function markComplete(topic: string) {
    await api.updateProgress({ item_type: "lesson", item_ref: topic, status: "completed" });
    load();
  }

  async function handleRegenerate() {
    setRegenerating(true);
    try {
      await api.regenerateRoadmap();
      await load();
    } finally {
      setRegenerating(false);
    }
  }

  if (loading) return <div className="max-w-4xl mx-auto px-6 py-14 text-slate-500">Loading roadmap...</div>;

  if (error || !roadmap) {
    return (
      <div className="max-w-4xl mx-auto px-6 py-14 text-center">
        <p className="text-slate-600 mb-4">You don&apos;t have a roadmap yet.</p>
        <Link href="/skills" className="rounded-full bg-brand-600 px-6 py-2.5 text-white font-medium">
          Run a skill assessment
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-14">
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-3xl font-bold text-slate-900">Roadmap: {roadmap.career_goal}</h1>
        <button
          onClick={handleRegenerate}
          disabled={regenerating}
          className="text-sm rounded-full border border-slate-300 px-4 py-2 hover:border-brand-400 disabled:opacity-50"
        >
          {regenerating ? "Regenerating..." : "Regenerate roadmap"}
        </button>
      </div>
      <p className="text-sm text-slate-500 mb-8">
        Generated {roadmap.generated_by === "llm" ? "by AI" : "with rule-based planning"} ·{" "}
        {roadmap.weeks.length} weeks
      </p>

      <div className="space-y-5">
        {roadmap.weeks.map((week) => (
          <div key={week.week_number} className="bg-white border border-slate-200 rounded-2xl p-6">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-semibold text-slate-900">
                Week {week.week_number}: {week.topics.join(", ")}
              </h3>
              {week.is_completed ? (
                <span className="text-xs rounded-full bg-green-100 text-green-700 px-3 py-1">Completed</span>
              ) : (
                <button
                  onClick={() => markComplete(week.topics[0])}
                  className="text-xs rounded-full bg-slate-100 text-slate-700 px-3 py-1 hover:bg-slate-200"
                >
                  Mark complete
                </button>
              )}
            </div>
            <ul className="text-sm text-slate-600 list-disc list-inside mb-3">
              {week.learning_objectives.map((o, i) => (
                <li key={i}>{o}</li>
              ))}
            </ul>
            <div className="flex flex-wrap gap-2 mb-3">
              {week.resources.map((r, i) => (
                <a
                  key={i}
                  href={r.url || "#"}
                  target="_blank"
                  rel="noreferrer"
                  className="text-xs rounded-full bg-brand-50 text-brand-700 px-3 py-1 hover:bg-brand-100"
                >
                  {r.type}: {r.title}
                </a>
              ))}
            </div>
            <p className="text-sm text-slate-500">
              <span className="font-medium text-slate-700">Mini project:</span> {week.mini_project}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
