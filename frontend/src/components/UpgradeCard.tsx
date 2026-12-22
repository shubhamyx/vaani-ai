import { useEffect, useState } from "react";
import { api } from "../lib/api";
import { createCheckout, loadRazorpay, type RazorpayResponse } from "../lib/razorpay";
import type { Quota } from "../lib/types";

interface PlanOption {
  id: string;
  name: string;
  price_inr: number;
  included_minutes: number;
}

interface Subscribed {
  subscription_id: string;
  key_id: string;
  plan_name: string;
  price_inr: number;
}

const message = (err: unknown) => (err instanceof Error ? err.message : "Something went wrong");
const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

export function UpgradeCard({ quota, email, onUpgraded }: {
  quota: Quota;
  email: string;
  onUpgraded: () => void;
}) {
  const [plans, setPlans] = useState<PlanOption[]>([]);
  const [busy, setBusy] = useState<string | null>(null); // id of the plan being bought
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    api<PlanOption[]>("/api/billing/plans").then(setPlans).catch(() => setPlans([]));
  }, []);

  const canBuy = quota.plan === "trial" || quota.plan === "inactive";

  const upgrade = async (plan: PlanOption) => {
    setError(null);
    setSuccess(null);
    setBusy(plan.id);
    try {
      await loadRazorpay();
      const sub = await api<Subscribed>("/api/billing/subscribe", { method: "POST", body: { plan: plan.id } });

      const checkout = createCheckout({
        key: sub.key_id,
        subscription_id: sub.subscription_id,
        name: "Vaani AI",
        description: `${sub.plan_name} plan · ${inr(sub.price_inr)}/month`,
        prefill: { email },
        theme: { color: "#1c1917" },
        handler: async (response: RazorpayResponse) => {
          // Razorpay says it's paid; our server checks the signature before believing it.
          try {
            await api("/api/billing/verify", { method: "POST", body: response });
            setSuccess(`You're on ${sub.plan_name}. Thanks!`);
            onUpgraded();
          } catch (err) {
            setError(message(err));
          } finally {
            setBusy(null);
          }
        },
        modal: { ondismiss: () => setBusy(null) }, // closed without paying
      });
      checkout.on("payment.failed", (r) => {
        setError(r.error.description);
        setBusy(null);
      });
      checkout.open();
    } catch (err) {
      setError(message(err));
      setBusy(null);
    }
  };

  return (
    <section id="upgrade" className="scroll-mt-6 rounded-2xl bg-white p-6 ring-1 ring-stone-200">
      <h2 className="font-semibold">Plans</h2>

      {!canBuy ? (
        <p className="mt-1 text-sm text-stone-500">
          You're on <b>{quota.plan_name}</b>. To change or cancel your plan, contact us.
        </p>
      ) : (
        <>
          <p className="mt-1 text-sm text-stone-500">Billed monthly. Usage beyond included minutes is capped for safety.</p>
          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            {plans.map((p) => (
              <div key={p.id} className="rounded-2xl bg-stone-50 p-5 ring-1 ring-stone-200">
                <p className="font-semibold">{p.name}</p>
                <p className="mt-2 text-2xl font-semibold tracking-tight">
                  {inr(p.price_inr)}<span className="text-sm font-normal text-stone-500"> / month</span>
                </p>
                <p className="mt-1 text-sm text-stone-600">
                  {p.included_minutes.toLocaleString("en-IN")} minutes included
                </p>
                <button type="button" onClick={() => upgrade(p)} disabled={busy !== null}
                  className="mt-4 w-full rounded-xl bg-stone-900 py-2.5 text-sm font-medium text-white transition hover:bg-stone-800 disabled:opacity-60">
                  {busy === p.id ? "Opening checkout…" : `Upgrade to ${p.name}`}
                </button>
              </div>
            ))}
          </div>
        </>
      )}

      {success && <p className="mt-4 text-sm text-emerald-700">{success}</p>}
      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}
    </section>
  );
}