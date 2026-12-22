import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router";
import { useAuth } from "../auth/AuthContext";
import { ApiKeysCard } from "../components/ApiKeysCard";
import { PlanCard } from "../components/PlanCard";
import { UpgradeCard } from "../components/UpgradeCard";
import { UsageCard } from "../components/UsageCard";
import { api } from "../lib/api";
import type { Quota } from "../lib/types";

const QUICKSTART = `import asyncio, websockets

async def main():
    url = "ws://localhost:8000/ws/ORDER123?role=driver&lang=kn-IN"
    headers = {"x-api-key": "vk_live_..."}
    async with websockets.connect(url, additional_headers=headers) as ws:
        await ws.send(open("clip.ogg", "rb").read())  # driver speaks
        print(await ws.recv())                        # translated replies arrive here

asyncio.run(main())`;

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [quota, setQuota] = useState<Quota | null>(null);

  // One quota for the whole page: the plan card and the upgrade card always agree.
  const loadQuota = useCallback(() => {
    api<Quota>("/api/billing/quota").then(setQuota).catch(() => setQuota(null));
  }, []);

  useEffect(() => {
    loadQuota();
  }, [loadQuota]);

  if (!user) return null;

  return (
    <div className="mx-auto max-w-3xl px-6 py-8">
      <header className="flex items-center justify-between">
        <div>
          <Link to="/" className="text-sm font-semibold tracking-tight">Vaani</Link>
          <p className="text-sm text-stone-500">{user.org.name}</p>
        </div>
        <div className="flex items-center gap-3 text-sm">
          <span className="hidden text-stone-500 sm:inline">{user.email}</span>
          <button type="button" onClick={logout}
            className="rounded-full px-4 py-2 ring-1 ring-stone-200 transition hover:bg-white">
            Log out
          </button>
        </div>
      </header>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        <PlanCard quota={quota} />
        <Link to="/dashboard/demo"
          className="group rounded-2xl bg-white px-6 py-5 ring-1 ring-stone-200 transition hover:ring-stone-400">
          <p className="text-sm text-stone-500">Try it</p>
          <p className="mt-1 text-lg font-semibold">
            Start a demo call <span className="inline-block transition group-hover:translate-x-1">→</span>
          </p>
        </Link>
      </div>

      <div className="mt-6 space-y-6">
        <UsageCard />
        {quota && <UpgradeCard quota={quota} email={user.email} onUpgraded={loadQuota} />}
        <ApiKeysCard />

        <section className="rounded-2xl bg-white p-6 ring-1 ring-stone-200">
          <h2 className="font-semibold">Quickstart</h2>
          <p className="mt-1 text-sm text-stone-500">
            Open one WebSocket per person in the call. Same room code = same call.
          </p>
          <pre className="mt-4 overflow-x-auto rounded-xl bg-stone-900 p-4 text-xs leading-relaxed text-stone-100">
            <code>{QUICKSTART}</code>
          </pre>
        </section>
      </div>
    </div>
  );
}