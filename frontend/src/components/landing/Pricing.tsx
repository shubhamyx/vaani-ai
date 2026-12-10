import { Link } from "react-router";

const CONTACT_EMAIL = "shubhy2562@gmail.com";

const PLANS = [
  {
    name: "Trial",
    price: "Free",
    period: "for 7 days",
    minutes: "30 minutes included",
    features: ["All 5 languages", "Dashboard demo calls", "1 API key"],
    cta: "Start free trial",
    href: "/signup",
    featured: false,
  },
  {
    name: "Starter",
    price: "₹1,999",
    period: "per month",
    minutes: "1,000 minutes · then ₹2/min",
    features: ["All 5 languages", "Up to 10 API keys", "Usage dashboard", "Email support"],
    cta: "Start with a trial",
    href: "/signup",
    featured: true,
  },
  {
    name: "Growth",
    price: "₹9,999",
    period: "per month",
    minutes: "6,000 minutes · then ₹1.60/min",
    features: ["Everything in Starter", "Priority support", "Higher rate limits"],
    cta: "Start with a trial",
    href: "/signup",
    featured: false,
  },
  {
    name: "Enterprise",
    price: "Custom",
    period: "volume pricing",
    minutes: "Phone-call (CPaaS) integration",
    features: ["Dedicated capacity", "Custom languages", "SLA and invoicing"],
    cta: "Talk to us",
    href: `mailto:${CONTACT_EMAIL}`,
    featured: false,
  },
];

export function Pricing() {
  return (
    <section id="pricing" className="scroll-mt-20 border-t border-stone-200/70 bg-white">
      <div className="mx-auto max-w-6xl px-6 py-20">
        <p className="text-sm font-medium text-stone-500">Pricing</p>
        <h2 className="mt-2 max-w-xl text-3xl font-semibold tracking-tight sm:text-4xl">
          Pay for the minutes you translate.
        </h2>
        <p className="mt-3 text-stone-600">Every plan starts with a 7-day free trial. No card needed to try it.</p>

        <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {PLANS.map((p) => {
            const external = p.href.startsWith("mailto:");
            const btn = `mt-6 block rounded-full px-4 py-2.5 text-center text-sm font-medium transition ${
              p.featured ? "bg-white text-stone-900 hover:bg-stone-100" : "bg-stone-900 text-white hover:bg-stone-800"}`;
            return (
              <div key={p.name}
                className={`flex flex-col rounded-3xl p-6 ${
                  p.featured ? "bg-stone-900 text-white" : "bg-stone-50 ring-1 ring-stone-200"}`}>
                <div className="flex items-center justify-between">
                  <h3 className="font-semibold">{p.name}</h3>
                  {p.featured && (
                    <span className="rounded-full bg-amber-300 px-2 py-0.5 text-[11px] font-medium text-stone-900">Popular</span>
                  )}
                </div>
                <p className="mt-4 text-3xl font-semibold tracking-tight">{p.price}</p>
                <p className={`text-sm ${p.featured ? "text-stone-400" : "text-stone-500"}`}>{p.period}</p>
                <p className={`mt-4 text-sm font-medium ${p.featured ? "text-amber-300" : "text-stone-900"}`}>{p.minutes}</p>
                <ul className={`mt-4 flex-1 space-y-2 text-sm ${p.featured ? "text-stone-300" : "text-stone-600"}`}>
                  {p.features.map((f) => <li key={f}>✓ {f}</li>)}
                </ul>
                {external
                  ? <a href={p.href} className={btn}>{p.cta}</a>
                  : <Link to={p.href} className={btn}>{p.cta}</Link>}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}