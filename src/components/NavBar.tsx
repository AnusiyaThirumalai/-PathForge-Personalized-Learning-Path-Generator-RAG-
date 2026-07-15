"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { clearToken } from "@/lib/api";

export default function NavBar() {
  const [loggedIn, setLoggedIn] = useState(false);

  useEffect(() => {
    setLoggedIn(!!localStorage.getItem("access_token"));
  }, []);

  function handleLogout() {
    clearToken();
    window.location.href = "/";
  }

  return (
    <header className="border-b border-slate-200 bg-white/80 backdrop-blur sticky top-0 z-10">
      <div className="max-w-6xl mx-auto flex items-center justify-between px-6 py-4">
        <Link href="/" className="font-semibold text-lg tracking-tight text-brand-700">
          PathForge
        </Link>
        <nav className="flex items-center gap-6 text-sm font-medium text-slate-600">
          {loggedIn ? (
            <>
              <Link href="/dashboard" className="hover:text-brand-600">Dashboard</Link>
              <Link href="/skills" className="hover:text-brand-600">Skill Assessment</Link>
              <Link href="/roadmap" className="hover:text-brand-600">Roadmap</Link>
              <button onClick={handleLogout} className="text-slate-400 hover:text-red-500">
                Log out
              </button>
            </>
          ) : (
            <>
              <Link href="/login" className="hover:text-brand-600">Log in</Link>
              <Link
                href="/register"
                className="rounded-full bg-brand-600 px-4 py-2 text-white hover:bg-brand-700"
              >
                Get started
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
