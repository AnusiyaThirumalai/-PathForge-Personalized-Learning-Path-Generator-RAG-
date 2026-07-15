"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, SkillAnalysis } from "@/lib/api";

export default function SkillsPage() {
  const router = useRouter();
  const [roles, setRoles] = useState<string[]>([]);
  const [careerGoal, setCareerGoal] = useState("");
  const [skillsInput, setSkillsInput] = useState("");
  const [analysis, setAnalysis] = useState<SkillAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.listRoles().then((r) => setRoles(r.roles)).catch(() => {});
  }, []);

  const currentSkills = skillsInput
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);

  async function handleAnalyze(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const result = await api.analyzeSkills({ current_skills: currentSkills, career_goal: careerGoal });
      setAnalysis(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleGenerateRoadmap() {
    setGenerating(true);
    setError(null);
    try {
      await api.generateRoadmap({ current_skills: currentSkills, career_goal: careerGoal, weeks: 8 });
      router.push("/roadmap");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Roadmap generation failed");
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-14">
      <h1 className="text-3xl font-bold text-slate-900 mb-2">Skill Assessment</h1>
      <p className="text-slate-600 mb-8">
        Tell us what you know and where you want to go. We&apos;ll find the gaps.
      </p>

      <form onSubmit={handleAnalyze} className="space-y-5 bg-white border border-slate-200 rounded-2xl p-6">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Career goal</label>
          <input
            list="roles"
            required
            value={careerGoal}
            onChange={(e) => setCareerGoal(e.target.value)}
            placeholder="e.g. Machine Learning Engineer"
            className="w-full rounded-lg border border-slate-300 px-4 py-2 focus:border-brand-500 focus:outline-none"
          />
          <datalist id="roles">
            {roles.map((r) => (
              <option key={r} value={r} />
            ))}
          </datalist>
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Current skills <span className="text-slate-400 font-normal">(comma-separated)</span>
          </label>
          <textarea
            required
            value={skillsInput}
            onChange={(e) => setSkillsInput(e.target.value)}
            placeholder="Python, SQL, Pandas"
            rows={3}
            className="w-full rounded-lg border border-slate-300 px-4 py-2 focus:border-brand-500 focus:outline-none"
          />
        </div>
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          type="submit"
          disabled={loading}
          className="rounded-full bg-brand-600 px-6 py-2.5 text-white font-medium hover:bg-brand-700 disabled:opacity-50"
        >
          {loading ? "Analyzing..." : "Analyze skill gap"}
        </button>
      </form>

      {analysis && (
        <div className="mt-8 bg-white border border-slate-200 rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Results for {analysis.career_goal}</h2>
            <span className="text-sm font-medium text-brand-600">
              {analysis.completion_percentage}% ready
            </span>
          </div>
          <div className="grid grid-cols-2 gap-6">
            <div>
              <p className="text-sm font-medium text-slate-500 mb-2">You already have</p>
              <div className="flex flex-wrap gap-2">
                {analysis.matched_skills.map((s) => (
                  <span key={s} className="text-xs rounded-full bg-green-100 text-green-700 px-3 py-1">
                    {s}
                  </span>
                ))}
                {analysis.matched_skills.length === 0 && (
                  <span className="text-xs text-slate-400">None yet</span>
                )}
              </div>
            </div>
            <div>
              <p className="text-sm font-medium text-slate-500 mb-2">Missing skills</p>
              <div className="flex flex-wrap gap-2">
                {analysis.missing_skills.map((s) => (
                  <span key={s} className="text-xs rounded-full bg-amber-100 text-amber-700 px-3 py-1">
                    {s}
                  </span>
                ))}
                {analysis.missing_skills.length === 0 && (
                  <span className="text-xs text-slate-400">You&apos;re all set!</span>
                )}
              </div>
            </div>
          </div>
          <button
            onClick={handleGenerateRoadmap}
            disabled={generating}
            className="mt-6 rounded-full bg-slate-900 px-6 py-2.5 text-white font-medium hover:bg-slate-800 disabled:opacity-50"
          >
            {generating ? "Building your roadmap..." : "Generate my learning roadmap"}
          </button>
        </div>
      )}
    </div>
  );
}
