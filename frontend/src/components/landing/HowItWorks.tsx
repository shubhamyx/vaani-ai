const STEPS = [
  {
    n: "01",
    title: "Create an API key",
    body: "Sign up, open the dashboard and create a key for your server. Takes under a minute.",
  },
  {
    n: "02",
    title: "Connect both sides of the call",
    body: "Open one WebSocket per person with their language. Same room code means same call.",
  },
  {
    n: "03",
    title: "Everyone hears their own language",
    body: "Each push-to-talk turn is transcribed, translated and spoken back in about 3 seconds.",
  },
];

export function HowItWorks() {
  return (
    // scroll-mt-20: when jumping to #how, leave room for the sticky nav
    <section id="how" className="scroll-mt-20 border-t border-stone-200/70 bg-white">
      <div className="mx-auto max-w-6xl px-6 py-20">
        <p className="text-sm font-medium text-stone-500">How it works</p>
        <h2 className="mt-2 max-w-xl text-3xl font-semibold tracking-tight sm:text-4xl">
          Three steps from signup to your first translated call.
        </h2>

        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {STEPS.map((s) => (
            <div key={s.n} className="rounded-3xl bg-stone-50 p-6 ring-1 ring-stone-200">
              <span className="font-mono text-sm text-stone-400">{s.n}</span>
              <h3 className="mt-4 text-lg font-semibold">{s.title}</h3>
              <p className="mt-2 leading-relaxed text-stone-600">{s.body}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}