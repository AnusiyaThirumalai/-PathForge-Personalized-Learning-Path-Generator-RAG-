const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

export function setToken(token: string) {
  localStorage.setItem("access_token", token);
}

export function clearToken() {
  localStorage.removeItem("access_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || "Request failed");
  }
  return res.json();
}

export interface SkillAnalysis {
  career_goal: string;
  matched_skills: string[];
  missing_skills: string[];
  completion_percentage: number;
}

export interface RoadmapWeek {
  week_number: number;
  topics: string[];
  learning_objectives: string[];
  resources: { title: string; url: string; type: string }[];
  mini_project: string;
  expected_outcome: string;
  is_completed: boolean;
}

export interface Roadmap {
  id: number;
  career_goal: string;
  missing_skills: string[];
  generated_by: string;
  created_at: string;
  is_active: boolean;
  weeks: RoadmapWeek[];
}

export interface Dashboard {
  career_goal: string | null;
  current_skills: string[];
  missing_skills: string[];
  progress_percentage: number;
  active_roadmap_id: number | null;
  completed_weeks: number;
  total_weeks: number;
  recent_progress: { item_type: string; item_ref: string; status: string; completed_at: string }[];
}

export const api = {
  register: (payload: { name: string; email: string; password: string; career_goal?: string }) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),

  login: (payload: { email: string; password: string }) =>
    request<{ access_token: string; token_type: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  me: () => request("/api/auth/me"),

  analyzeSkills: (payload: { current_skills: string[]; career_goal: string }) =>
    request<SkillAnalysis>("/api/analyze-skills", { method: "POST", body: JSON.stringify(payload) }),

  listRoles: () => request<{ roles: string[] }>("/api/skills/roles"),

  generateRoadmap: (payload: { current_skills: string[]; career_goal: string; weeks: number }) =>
    request<Roadmap>("/api/generate-roadmap", { method: "POST", body: JSON.stringify(payload) }),

  regenerateRoadmap: () => request<Roadmap>("/api/roadmap/regenerate", { method: "POST" }),

  getActiveRoadmap: () => request<Roadmap>("/api/roadmap/active"),

  getDashboard: () => request<Dashboard>("/api/dashboard"),

  updateProgress: (payload: { item_type: string; item_ref: string; status: string }) =>
    request("/api/progress/update", { method: "PUT", body: JSON.stringify(payload) }),

  recommendCourses: (payload: { career_goal: string; current_skills: string[]; top_k: number }) =>
    request("/api/recommend-courses", { method: "POST", body: JSON.stringify(payload) }),

  recommendProjects: (payload: { career_goal: string; current_skills: string[]; top_k: number }) =>
    request("/api/recommend-projects", { method: "POST", body: JSON.stringify(payload) }),

  recommendCertifications: (payload: { career_goal: string; current_skills: string[]; top_k: number }) =>
    request("/api/recommend-certifications", { method: "POST", body: JSON.stringify(payload) }),
};
