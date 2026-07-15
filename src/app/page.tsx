import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="max-w-6xl mx-auto px-6 py-20">
      <div className="max-w-2xl">
        <p className="text-sm font-semibold text-brand-600 mb-3">RAG-POWERED CAREER MENTOR</p>
        <h1 className="text-5xl font-bold tracking-tight text-slate-900 mb-6">
          Your personalized path to any tech career.
        </h1>
        <p className="text-lg text-slate-600 mb-8">
          Tell us your skills and your career goal. We&apos;ll find the gaps, retrieve
          the best courses, projects, and certifications, and build you a
          week-by-week roadmap that adapts as you learn.
        </p>
        <div className="flex gap-4">
          <Link
            href="/register"
            className="rounded-full bg-brand-600 px-6 py-3 text-white font-medium hover:bg-brand-700"
          >
            Build my roadmap
          </Link>
          <Link
            href="/login"
            className="rounded-full border border-slate-300 px-6 py-3 font-medium text-slate-700 hover:border-brand-400"
          >
            I already have an account
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 mt-20">
        {[
          {
            title: "1. Skill gap analysis",
            body: "Compare your current skills against a target role's requirements.",
          },
          {
            title: "2. RAG retrieval",
            body: "We embed your goals and search a knowledge base of courses, projects, and certifications.",
          },
          {
            title: "3. Weekly roadmap",
            body: "Get an adaptive, week-by-week plan with mini-projects and expected outcomes.",
          },
        ].map((f) => (
          <div key={f.title} className="rounded-2xl border border-slate-200 bg-white p-6">
            <h3 className="font-semibold text-slate-900 mb-2">{f.title}</h3>
            <p className="text-sm text-slate-600">{f.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
