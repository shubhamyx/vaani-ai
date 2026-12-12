import { useEffect, useState } from "react";
import { LANG_NAME } from "../data/demoTypes";
import { api } from "../lib/api";
import type { UsageSummary } from "../lib/types";

const RANGES = [7, 30] as const;
const lang = (c: string) => LANG_NAME[c] ?? c;
const mins = (m: number) => m === 0 ? "0" : m < 1 ? m.toFixed(2) : m < 10 ? m.toFixed(1) : Math.round(m).toString();
const secs = (ms: number | null) => (ms === null ? "–" : `${(ms / 1000).toFixed(1)} s`);
const shortDate = (iso: string) =>
  new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short" });

function Stat({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <div className="rounded-2xl bg-stone-50 p-4 ring-1 ring-stone-200">
      <p className="text-xs text-stone-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold tracking-tight">{value}</p>
      <p className="mt-0.5 text-xs text-stone-400">{note}</p>
    </div>
  );
}

/** One bar per day. The full-height column is the hover target, bigger than the bar. */
function DailyBars({ data }: { data: UsageSummary["by_day"] }) {
  const max = Math.max(...data.map((d) => d.minutes)) || 1;
  return (
    <div>
      <div className="relative flex h-40 items-end gap-[2px] border-b border-stone-200">
        {/* one recessive reference line at the top of the scale */}
        <div className="pointer-events-none absolute inset-x-0 top-0 border-t border-dashed border-stone-200" />
        <span className="pointer-events-none absolute right-0 top-0 -translate-y-full pb-1 text-[11px] text-stone-400">
          {mins(max)} min
        </span>
        {data.map((d) => (
          <div key={d.day} className="group relative flex h-full flex-1 items-end">
            <div
              className="mx-auto w-full rounded-t-[4px] bg-stone-900 transition group-hover:bg-stone-600"
              style={{ height: d.minutes > 0 ? `${Math.max((d.minutes / max) * 100, 2)}%` : "0%" }}
            />
            <div className="pointer-events-none absolute bottom-full left-1/2 z-10 mb-2 hidden -translate-x-1/2 whitespace-nowrap rounded-lg bg-stone-900 px-2.5 py-1.5 text-xs text-white shadow group-hover:block">
              {shortDate(d.day)} · {mins(d.minutes)} min · {d.turns} turns
            </div>
          </div>
        ))}
      </div>
      <div className="mt-1.5 flex justify-between text-[11px] text-stone-400">
        <span>{shortDate(data[0].day)}</span>
        <span>{shortDate(data[data.length - 1].day)}</span>
      </div>
    </div>
  );
}

export function UsageCard() {
  const [days, setDays] = useState<(typeof RANGES)[number]>(30);
  const [data, setData] = useState<UsageSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false; // ignore a slow response for a range the user already left
    api<UsageSummary>(`/api/usage?days=${days}`)
      .then((d) => { if (!cancelled) { setData(d); setError(null); } })
      .catch((e) => { if (!cancelled) setError(e instanceof Error ? e.message : "Could not load usage"); });
    return () => { cancelled = true; };
  }, [days]);

  const maxPair = Math.max(...(data?.by_pair.map((p) => p.minutes) ?? [0]), 0.1);

  return (
    <section className="rounded-2xl bg-white p-6 ring-1 ring-stone-200">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 className="font-semibold">Usage</h2>
          <p className="mt-1 text-sm text-stone-500">Billed on minutes of translated speech delivered.</p>
        </div>
        <div className="flex rounded-full bg-stone-100 p-1 text-sm">
          {RANGES.map((r) => (
            <button key={r} type="button" onClick={() => setDays(r)}
              className={`rounded-full px-3 py-1 transition ${days === r ? "bg-white shadow-sm" : "text-stone-500"}`}>
              {r} days
            </button>
          ))}
        </div>
      </div>

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
      {!data && !error && <p className="mt-6 text-sm text-stone-400">Loading…</p>}

      {data && (
        <>
          <div className="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4">
            <Stat label="Minutes this month" value={mins(data.month_minutes)} note="counts toward your plan" />
            <Stat label="Turns" value={data.totals.turns.toString()} note={`last ${data.days} days`} />
            <Stat label="Median delay" value={secs(data.totals.p50_latency_ms)} note="typical turn" />
            <Stat label="p95 delay" value={secs(data.totals.p95_latency_ms)} note="1 in 20 turns is slower" />
          </div>

          {data.totals.turns === 0 ? (
            <p className="mt-8 text-sm text-stone-400">
              No calls in the last {data.days} days. Make a demo call or connect with an API key to see usage here.
            </p>
          ) : (
            <>
              <h3 className="mt-8 text-sm font-medium">Minutes per day, last {data.days} days</h3>
              <div className="mt-6">
                <DailyBars data={data.by_day} />
              </div>

              <div className="mt-8 grid gap-8 md:grid-cols-2">
                <div>
                  <h3 className="text-sm font-medium">Minutes by language pair</h3>
                  <ul className="mt-3 space-y-2.5">
                    {data.by_pair.map((p) => (
                      <li key={p.source_lang + p.target_lang} className="text-sm">
                        <div className="flex justify-between gap-2">
                          <span>{lang(p.source_lang)} → {lang(p.target_lang)}</span>
                          <span className="text-stone-500">{mins(p.minutes)} min</span>
                        </div>
                        <div className="mt-1 h-2 rounded-full bg-stone-100">
                          <div className="h-2 rounded-full bg-stone-900" style={{ width: `${(p.minutes / maxPair) * 100}%` }} />
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>

                <div>
                  <h3 className="text-sm font-medium">By API key</h3>
                  <table className="mt-3 w-full text-sm">
                    <thead>
                      <tr className="text-left text-xs text-stone-400">
                        <th className="pb-2 font-normal">Key</th>
                        <th className="pb-2 text-right font-normal">Turns</th>
                        <th className="pb-2 text-right font-normal">Minutes</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100">
                      {data.by_key.map((k) => (
                        <tr key={k.key_id ?? "demo"}>
                          <td className="py-2">
                            {k.name}
                            {k.prefix && <span className="ml-2 font-mono text-xs text-stone-400">{k.prefix}…</span>}
                          </td>
                          <td className="py-2 text-right">{k.turns}</td>
                          <td className="py-2 text-right">{mins(k.minutes)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </>
      )}
    </section>
  );
}