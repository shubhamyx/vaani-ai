import { Link } from "react-router";

/** Real outputs from our own pipeline during testing, not invented copy. */
const CALL = [
  {
    who: "Customer",
    lang: "हिन्दी",
    said: "भैया, मैं गेट के पास खड़ा हूँ।",
    heardLang: "ಕನ್ನಡ",
    heard: "ನಾನು gate ಹತ್ರ ನಿಂತಿರ್ತೀನಿ.",
    side: "left" as const,
  },
  {
    who: "Rider",
    lang: "ಕನ್ನಡ",
    said: "ಬೇಗ ಬನ್ನಿ.",
    heardLang: "हिन्दी",
    heard: "जल्दी आओ ना।",
    side: "right" as const,
  },
];

function ConversationMock() {
  return (
    <div className="rounded-3xl bg-white p-5 shadow-sm ring-1 ring-stone-200 sm:p-6">
      <div className="flex items-center justify-between text-xs text-stone-400">
        <span className="flex items-center gap-2">
          <span className="size-2 animate-pulse rounded-full bg-red-500" />
          Live call · Order #4821
        </span>
        <span>~3 s per turn</span>
      </div>

      <div className="mt-6 space-y-5">
        {CALL.map((m) => (
          <div key={m.who} className={`flex flex-col ${m.side === "right" ? "items-end" : "items-start"}`}>
            <span className="mb-1.5 text-xs text-stone-400">{m.who} speaks {m.lang}</span>
            <div className={`max-w-[85%] rounded-3xl px-4 py-3 ${
              m.side === "right"
                ? "rounded-br-md bg-stone-900 text-white"
                : "rounded-bl-md bg-stone-100 text-stone-900"}`}>
              <p className="text-[15px]">{m.said}</p>
            </div>
            <div className={`mt-2 flex max-w-[85%] items-center gap-2 text-sm text-stone-500 ${
              m.side === "right" ? "flex-row-reverse" : ""}`}>
              <span className="shrink-0 rounded-full bg-amber-100 px-2 py-0.5 text-[11px] font-medium text-amber-900">
                heard in {m.heardLang}
              </span>
              <span>{m.heard}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function Hero() {
  return (
    <section className="mx-auto grid max-w-6xl items-center gap-12 px-6 pb-20 pt-14 md:grid-cols-2 md:pt-24">
      <div>
        <p className="inline-flex items-center gap-2 rounded-full bg-white px-3 py-1 text-xs text-stone-600 ring-1 ring-stone-200">
          <span className="size-1.5 rounded-full bg-emerald-500" />
          Hindi · English · Kannada · Tamil · Telugu
        </p>

        <h1 className="mt-6 text-4xl font-semibold leading-[1.08] tracking-tight sm:text-5xl lg:text-6xl">
          The rider speaks Kannada.
          <br />
          <span className="text-stone-400">The customer hears Hindi.</span>
        </h1>

        <p className="mt-6 max-w-md text-lg leading-relaxed text-stone-600">
          Vaani is a voice translation API for delivery and ride-hailing calls.
          Plug it into your calling flow, and language stops being the reason an order goes wrong.
        </p>

        <div className="mt-8 flex flex-wrap gap-3">
          <Link to="/signup"
            className="rounded-full bg-stone-900 px-6 py-3 font-medium text-white transition hover:bg-stone-800">
            Start 7-day free trial
          </Link>
          <a href="#demo"
            className="rounded-full px-6 py-3 font-medium text-stone-700 ring-1 ring-stone-300 transition hover:bg-white">
            Hear it work
          </a>
        </div>
        <p className="mt-4 text-sm text-stone-400">No card needed.</p>
      </div>

      <ConversationMock />
    </section>
  );
}