import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../lib/api";
import type { ApiKey } from "../lib/types";

type CreatedKey = ApiKey & { key: string };

const message = (err: unknown) => (err instanceof Error ? err.message : "Something went wrong");

function formatDate(iso: string | null): string {
  if (!iso) return "Never";
  return new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });
}

export function ApiKeysCard() {
  const [keys, setKeys] = useState<ApiKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [creating, setCreating] = useState(false);
  const [newKey, setNewKey] = useState<CreatedKey | null>(null); // shown once, then gone
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setKeys(await api<ApiKey[]>("/api/keys"));
    } catch (err) {
      setError(message(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const create = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setCreating(true);
    try {
      const created = await api<CreatedKey>("/api/keys", { method: "POST", body: { name } });
      setNewKey(created);
      setCopied(false);
      setName("");
      await load();
    } catch (err) {
      setError(message(err));
    } finally {
      setCreating(false);
    }
  };

  const revoke = async (key: ApiKey) => {
    if (!window.confirm(`Revoke "${key.name}"? Anything using this key stops working immediately.`)) return;
    try {
      await api(`/api/keys/${key.id}`, { method: "DELETE" });
      if (newKey?.id === key.id) setNewKey(null);
      await load();
    } catch (err) {
      setError(message(err));
    }
  };

  const copy = async () => {
    if (!newKey) return;
    await navigator.clipboard.writeText(newKey.key);
    setCopied(true);
  };

  return (
    <section className="rounded-2xl bg-white p-6 ring-1 ring-stone-200">
      <h2 className="font-semibold">API keys</h2>
      <p className="mt-1 text-sm text-stone-500">
        Your servers use these to open translated calls. Keep them secret.
      </p>

      {/* Freshly created key: the only time the full key is visible */}
      {newKey && (
        <div className="mt-5 rounded-xl bg-amber-50 p-4 ring-1 ring-amber-200">
          <p className="text-sm font-medium text-amber-900">Copy this key now. You won't see it again.</p>
          <div className="mt-3 flex items-center gap-2">
            <code className="flex-1 break-all rounded-lg bg-white px-3 py-2 font-mono text-xs ring-1 ring-amber-200">
              {newKey.key}
            </code>
            <button type="button" onClick={copy}
              className="rounded-lg bg-stone-900 px-3 py-2 text-xs font-medium text-white hover:bg-stone-800">
              {copied ? "Copied" : "Copy"}
            </button>
          </div>
          <button type="button" onClick={() => setNewKey(null)}
            className="mt-3 text-xs text-amber-900 underline-offset-4 hover:underline">
            I've saved it
          </button>
        </div>
      )}

      {/* Create */}
      <form onSubmit={create} className="mt-5 flex gap-2">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Key name, e.g. Production server"
          maxLength={60}
          required
          className="flex-1 rounded-xl bg-stone-50 px-4 py-2.5 text-sm ring-1 ring-stone-200 outline-none focus:ring-2 focus:ring-stone-900"
        />
        <button type="submit" disabled={creating}
          className="rounded-xl bg-stone-900 px-4 py-2.5 text-sm font-medium text-white hover:bg-stone-800 disabled:opacity-60">
          {creating ? "Creating…" : "Create key"}
        </button>
      </form>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      {/* List */}
      <div className="mt-5 divide-y divide-stone-100">
        {loading && <p className="py-4 text-sm text-stone-400">Loading…</p>}
        {!loading && keys.length === 0 && (
          <p className="py-4 text-sm text-stone-400">No keys yet. Create one to start integrating.</p>
        )}
        {keys.map((k) => {
          const revoked = k.revoked_at !== null;
          return (
            <div key={k.id} className={`flex items-center justify-between gap-4 py-3 ${revoked ? "opacity-50" : ""}`}>
              <div className="min-w-0">
                <p className="truncate text-sm font-medium">{k.name}</p>
                <p className="mt-0.5 font-mono text-xs text-stone-500">{k.prefix}…</p>
                <p className="mt-0.5 text-xs text-stone-400">
                  Created {formatDate(k.created_at)} · Last used {formatDate(k.last_used_at)}
                </p>
              </div>
              {revoked ? (
                <span className="shrink-0 rounded-full bg-stone-100 px-3 py-1 text-xs text-stone-500">Revoked</span>
              ) : (
                <button type="button" onClick={() => revoke(k)}
                  className="shrink-0 rounded-full px-3 py-1 text-xs text-red-600 ring-1 ring-stone-200 hover:bg-red-50">
                  Revoke
                </button>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}