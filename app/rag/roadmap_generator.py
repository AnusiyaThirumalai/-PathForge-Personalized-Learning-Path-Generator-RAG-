"""
Roadmap generation.

Builds a weekly, structured learning roadmap from retrieved RAG context.
If OPENAI_API_KEY is configured, an LLM produces the plan following the
career-mentor prompt template. Otherwise a deterministic rule-based
generator distributes missing skills and retrieved resources evenly across
weeks, so the feature is fully testable and demoable without any API key.
"""
from __future__ import annotations

import json
from typing import Any

from app.core.config import settings
from app.rag.retriever import Retriever

SYSTEM_PROMPT = """You are an experienced AI Career Mentor.

Analyze the user's current skills. Compare them with the required skills for
the target career. Identify missing skills. Use the retrieved learning
resources to create a personalized learning roadmap.

Recommend: courses, projects, certifications, books, and interview
preparation. Generate a weekly learning plan with estimated completion time.

Respond ONLY with valid JSON matching this schema, no prose, no markdown
fences:
{
  "weeks": [
    {
      "week_number": 1,
      "topics": ["..."],
      "learning_objectives": ["..."],
      "resources": [{"title": "...", "url": "...", "type": "course|project|certification|book"}],
      "mini_project": "...",
      "expected_outcome": "..."
    }
  ]
}
"""


class RoadmapGenerator:
    def __init__(self) -> None:
        self._retriever = Retriever()

    def _gather_context(self, missing_skills: list[str], career_goal: str) -> list[dict[str, Any]]:
        query = f"{career_goal} learning resources for: {', '.join(missing_skills)}"
        return self._retriever.retrieve(query, top_k=15)

    def generate(
        self, current_skills: list[str], missing_skills: list[str], career_goal: str, weeks: int = 8
    ) -> dict[str, Any]:
        context_docs = self._gather_context(missing_skills, career_goal)

        if settings.llm_enabled:
            plan = self._generate_with_llm(current_skills, missing_skills, career_goal, weeks, context_docs)
            plan["generated_by"] = "llm"
        else:
            plan = self._generate_rule_based(missing_skills, weeks, context_docs)
            plan["generated_by"] = "rule-based"

        plan["missing_skills"] = missing_skills
        plan["career_goal"] = career_goal
        return plan

    # ---------- LLM path ----------
    def _generate_with_llm(
        self,
        current_skills: list[str],
        missing_skills: list[str],
        career_goal: str,
        weeks: int,
        context_docs: list[dict[str, Any]],
    ) -> dict[str, Any]:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        context_text = "\n".join(
            f"- {d['title']} ({d['category']}, {d['difficulty']}): {d.get('description', '')[:200]} [{d.get('url', '')}]"
            for d in context_docs
        )
        user_prompt = (
            f"Current skills: {', '.join(current_skills) or 'none'}\n"
            f"Career goal: {career_goal}\n"
            f"Missing skills: {', '.join(missing_skills)}\n"
            f"Number of weeks: {weeks}\n\n"
            f"Retrieved learning resources:\n{context_text}\n\n"
            "Generate the roadmap now, using ONLY resources from the retrieved list above where possible."
        )

        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        content = response.choices[0].message.content
        try:
            parsed = json.loads(content)
        except (json.JSONDecodeError, TypeError):
            # If the model ever misbehaves, fall back to the deterministic plan
            return self._generate_rule_based(missing_skills, weeks, context_docs)
        return parsed

    # ---------- Rule-based fallback ----------
    def _generate_rule_based(
        self, missing_skills: list[str], weeks: int, context_docs: list[dict[str, Any]]
    ) -> dict[str, Any]:
        skills = missing_skills or ["Foundations"]
        # Spread skills across weeks (repeat/cycle if fewer skills than weeks)
        skill_per_week = [skills[i % len(skills)] for i in range(weeks)]

        # Bucket retrieved docs by category for round-robin assignment
        by_category: dict[str, list[dict[str, Any]]] = {}
        for doc in context_docs:
            by_category.setdefault(doc.get("category", "course"), []).append(doc)

        week_plans = []
        for i in range(weeks):
            topic = skill_per_week[i]
            week_resources = []
            for cat in ["course", "book", "article"]:
                pool = by_category.get(cat, [])
                if pool:
                    week_resources.append(
                        {
                            "title": pool[i % len(pool)]["title"],
                            "url": pool[i % len(pool)].get("url", ""),
                            "type": cat,
                        }
                    )
            project_pool = by_category.get("project", [])
            mini_project = (
                project_pool[i % len(project_pool)]["title"]
                if project_pool
                else f"Build a small hands-on project applying {topic}"
            )

            week_plans.append(
                {
                    "week_number": i + 1,
                    "topics": [topic],
                    "learning_objectives": [
                        f"Understand the fundamentals of {topic}",
                        f"Apply {topic} in a practical exercise",
                    ],
                    "resources": week_resources
                    or [{"title": f"Self-study: {topic}", "url": "", "type": "course"}],
                    "mini_project": mini_project,
                    "expected_outcome": f"Comfortable using {topic} in real-world scenarios",
                    "is_completed": False,
                }
            )

        return {"weeks": week_plans}
