"""
Document processing pipeline: load raw learning-resource content from
multiple formats, normalize into a common document schema, and chunk long
text bodies before embedding.

Supported sources: JSON (primary catalog format), CSV, Markdown, PDF, and
web pages (via httpx). Each loader returns a list of normalized dicts:

    {
        "external_id": str,
        "title": str,
        "category": str,
        "difficulty": str,
        "estimated_hours": float,
        "required_skills": list[str],
        "provider": str,
        "url": str,
        "description": str,
    }
"""
from __future__ import annotations

import csv
import json
import re
import uuid
from pathlib import Path
from typing import Any


def _make_id(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{slug}-{uuid.uuid4().hex[:6]}"


def load_json(path: str | Path) -> list[dict[str, Any]]:
    """Load the primary catalog format: a JSON array of resource objects."""
    data = json.loads(Path(path).read_text())
    docs = []
    for item in data:
        docs.append(
            {
                "external_id": item.get("external_id") or _make_id(item["title"]),
                "title": item["title"],
                "category": item.get("category", "course"),
                "difficulty": item.get("difficulty", "beginner"),
                "estimated_hours": float(item.get("estimated_hours", 0)),
                "required_skills": item.get("required_skills", []),
                "provider": item.get("provider", ""),
                "url": item.get("url", ""),
                "description": item.get("description", ""),
            }
        )
    return docs


def load_csv(path: str | Path) -> list[dict[str, Any]]:
    docs = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            docs.append(
                {
                    "external_id": row.get("external_id") or _make_id(row["title"]),
                    "title": row["title"],
                    "category": row.get("category", "course"),
                    "difficulty": row.get("difficulty", "beginner"),
                    "estimated_hours": float(row.get("estimated_hours") or 0),
                    "required_skills": [
                        s.strip() for s in (row.get("required_skills") or "").split(";") if s.strip()
                    ],
                    "provider": row.get("provider", ""),
                    "url": row.get("url", ""),
                    "description": row.get("description", ""),
                }
            )
    return docs


def load_markdown(path: str | Path) -> list[dict[str, Any]]:
    """
    Parses a markdown file where each resource is a level-2 (`##`) heading
    followed by `key: value` metadata lines and a free-text description.
    """
    text = Path(path).read_text()
    sections = re.split(r"^##\s+", text, flags=re.MULTILINE)[1:]
    docs = []
    for section in sections:
        lines = section.strip().splitlines()
        title = lines[0].strip()
        meta: dict[str, str] = {}
        desc_lines = []
        in_desc = False
        for line in lines[1:]:
            if ":" in line and not in_desc:
                key, _, value = line.partition(":")
                meta[key.strip().lower()] = value.strip()
            else:
                in_desc = True
                desc_lines.append(line)
        docs.append(
            {
                "external_id": _make_id(title),
                "title": title,
                "category": meta.get("category", "article"),
                "difficulty": meta.get("difficulty", "beginner"),
                "estimated_hours": float(meta.get("estimated_hours", 0) or 0),
                "required_skills": [s.strip() for s in meta.get("required_skills", "").split(",") if s.strip()],
                "provider": meta.get("provider", ""),
                "url": meta.get("url", ""),
                "description": "\n".join(desc_lines).strip(),
            }
        )
    return docs


def load_pdf(path: str | Path) -> list[dict[str, Any]]:
    """Extracts text from a PDF and treats it as a single long-form resource."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    title = Path(path).stem.replace("_", " ").title()
    return [
        {
            "external_id": _make_id(title),
            "title": title,
            "category": "book",
            "difficulty": "intermediate",
            "estimated_hours": 0,
            "required_skills": [],
            "provider": "",
            "url": "",
            "description": text[:4000],
        }
    ]


async def load_web(url: str) -> list[dict[str, Any]]:
    """Fetches a web page and extracts a rough title/description pair."""
    import httpx

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        html = resp.text

    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    title = title_match.group(1).strip() if title_match else url
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()

    return [
        {
            "external_id": _make_id(title),
            "title": title,
            "category": "article",
            "difficulty": "beginner",
            "estimated_hours": 0.5,
            "required_skills": [],
            "provider": url.split("/")[2] if "//" in url else url,
            "url": url,
            "description": text[:2000],
        }
    ]


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    """Simple sliding-window chunker for long-form descriptions before embedding."""
    if len(text) <= chunk_size:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def document_to_embedding_text(doc: dict[str, Any]) -> str:
    """Builds the text blob that gets embedded for a given document."""
    skills = ", ".join(doc.get("required_skills", []))
    return (
        f"Title: {doc['title']}\n"
        f"Category: {doc.get('category', '')}\n"
        f"Difficulty: {doc.get('difficulty', '')}\n"
        f"Required skills: {skills}\n"
        f"Description: {doc.get('description', '')}"
    )
