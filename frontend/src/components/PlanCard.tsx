import { useEffect, useState } from "react";
import { Link } from "react-router";
import { api } from "../lib/api";
import type { Quota } from "../lib/types";

function daysLeft(iso: string | null): number {
  if (!iso) return 0;
  return Math.max(0, Math.ceil((new Date(iso).getTime() - Date.now()) / 86_400_000));
}

const fmt = (m: number) => (m === 0 ? "0" : m < 1 ? m.toFixed(2) : m < 10 ? m.toFixed(1) : Math.round(m).toLocaleString("en-IN"));

export function PlanCard() {
  const [q, setQ] = useState<Quota | null>(null);

  useEffect(() => {
    api<Quota>("/api/billing/quota").then(setQ).catch(() => setQ(null));
  }, []);

  if (!q) return <div className="rounded-2xl bg-stone-900 px-6 py-5 text-stone-400">Loading plan…</div>;

  const cap = q.included_minutes;
  const pct = cap ? Math.min(100, (q.used_minutes / cap) * 100) : 0;
  const days = daysLeft(q.trial_ends_at);

  return (
    <div className="rounded-2xl bg-stone-900 px-6 py-5 text-white">
      <div className="flex items-baseline justify-between gap-4">
        <p className="text-sm text-stone-400">{q.plan_name}</p>
        {q.period === "trial" && (
          <p className="text-sm text-stone-400">{days} {days === 1 ? "day" : "days"} left</p>
        )}
      </div>

      <p className="mt-1 text-2xl font-semibold">
        {fmt(q.used_minutes)}
        <span className="text-base font-normal text-stone-400">
          {cap ? ` of ${fmt(cap)} min` : " min"}{q.period === "month" ? " this month" : ""}
        </span>
      </p>

      {cap && (
        <div className="mt-3 h-1.5 rounded-full bg-white/10">
          <div className={`h-1.5 rounded-full ${q.allowed ? "bg-amber-300" : "bg-red-400"}`} style={{ width: `${pct}%` }} />
        </div>
      )}

      {!q.allowed && (
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white/10 px-4 py-3 text-sm">
          <span>{q.reason}</span>
          <Link to="/#pricing" className="rounded-full bg-white px-3 py-1 font-medium text-stone-900">See plans</Link>
        </div>
      )}
    </div>
  );
}