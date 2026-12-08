import { useAuth } from "../auth/AuthContext";

function daysLeft(iso: string | null): number {
  if (!iso) return 0;
  return Math.max(0, Math.ceil((new Date(iso).getTime() - Date.now()) / 86_400_000));
}

export default function Dashboard() {
  const { user, logout } = useAuth();
  if (!user) return null; // ProtectedRoute guarantees a user; this keeps TypeScript happy

  const trialDays = daysLeft(user.org.trial_ends_at);

  return (
    <div className="mx-auto max-w-3xl px-6 py-8">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold tracking-tight">Vaani</p>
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

      {user.org.plan === "trial" && (
        <div className="mt-8 rounded-2xl bg-stone-900 px-6 py-5 text-white">
          <p className="text-sm text-stone-400">Free trial</p>
          <p className="mt-1 text-2xl font-semibold">
            {trialDays} {trialDays === 1 ? "day" : "days"} left
          </p>
        </div>
      )}

      <div className="mt-6 rounded-2xl bg-white p-6 ring-1 ring-stone-200">
        <h2 className="font-semibold">API keys</h2>
        <p className="mt-1 text-sm text-stone-500">Coming in the next step.</p>
      </div>
    </div>
  );
}