"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Dashboard } from "@/lib/api";

export default function DashboardPage() {
  const [data, setData] = useState<Dashboard | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getDashboard()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="max-w-5xl mx-auto px-6 py-14 text-slate-500">Loading...</div>;

  if (!data) {
    return (
      <div className="max-w-5xl mx-auto px-6 py-14 text-center text-slate-500">
        Please log in to view your dashboard.
      </div>
    );
  }

  const weekProgress = data.total_weeks > 0 ? Math.round((data.completed_weeks / data.total_weeks) * 100) : 0;

  return (
    <div className="max-w-5xl mx-auto px-6 py-14">
      <h1 className="text-3xl font-bold text-slate-900 mb-1">Dashboard</h1>
      <p className="text-slate-600 mb-8">
        {data.career_goal ? `Working toward ${data.career_goal}` : "No career goal set yet"}
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-10">
        <StatCard label="Skill readiness" value={`${data.progress_percentage}%`} />
        <StatCard label="Roadmap progress" value={`${data.completed_weeks} / ${data.total_weeks} weeks`} />
        <StatCard label="Missing skills" value={String(data.missing_skills.length)} />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-2xl p-6">
          <h2 className="font-semibold text-slate-900 mb-3">Remaining skills</h2>
          <div className="flex flex-wrap gap-2">
            {data.missing_skills.map((s) => (
              <span key={s} className="text-xs rounded-full bg-amber-100 text-amber-700 px-3 py-1">
                {s}
              </span>
            ))}
            {data.missing_skills.length === 0 && (
              <p className="text-sm text-slate-400">No gaps — nice work!</p>
            )}
          </div>
          <Link href="/skills" className="inline-block mt-4 text-sm text-brand-600 font-medium hover:underline">
            Update skill assessment →
          </Link>
        </div>

        <div className="bg-white border border-slate-200 rounded-2xl p-6">
          <h2 className="font-semibold text-slate-900 mb-3">Recent activity</h2>
          <ul className="space-y-2">
            {data.recent_progress.map((p, i) => (
              <li key={i} className="text-sm text-slate-600 flex justify-between">
                <span>{p.item_ref}</span>
                <span className="text-slate-400">{new Date(p.completed_at).toLocaleDateString()}</span>
              </li>
            ))}
            {data.recent_progress.length === 0 && (
              <p className="text-sm text-slate-400">No completed items yet</p>
            )}
          </ul>
          <Link href="/roadmap" className="inline-block mt-4 text-sm text-brand-600 font-medium hover:underline">
            View full roadmap →
          </Link>
        </div>
      </div>

      <div className="mt-8">
        <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
          <div className="h-full bg-brand-500" style={{ width: `${weekProgress}%` }} />
        </div>
      </div>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-6">
      <p className="text-sm text-slate-500 mb-1">{label}</p>
      <p className="text-2xl font-bold text-slate-900">{value}</p>
    </div>
  );
}
