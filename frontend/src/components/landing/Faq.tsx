const FAQS = [
  {
    q: "Which languages are supported?",
    a: "Hindi, English, Kannada, Tamil and Telugu, in any pair. People can switch to Hindi or English mid-call; the language is detected on every turn.",
  },
  {
    q: "How fast is a translated turn?",
    a: "About 3 seconds from the end of speaking to the other person hearing it: speech recognition, translation and voice output combined.",
  },
  {
    q: "Does it work with our existing phone calls?",
    a: "Today Vaani connects through a WebSocket from your app or server. Direct integration with phone-call providers (CPaaS) is on the roadmap for Enterprise customers.",
  },
  {
    q: "Do you store call audio?",
    a: "No. Audio is processed in memory to produce the translation and is not saved by Vaani. It is sent to our speech provider for processing.",
  },
  {
    q: "How do you keep companies' data separate?",
    a: "Every connection is authenticated with your API key, and calls are isolated per company. Another company cannot join your rooms even with the same room code.",
  },
  {
    q: "What happens when the trial ends?",
    a: "Calls stop until you choose a plan. Your account, keys and settings are kept.",
  },
];

export function Faq() {
  return (
    <section id="faq" className="scroll-mt-20">
      <div className="mx-auto grid max-w-6xl gap-12 px-6 py-20 lg:grid-cols-[1fr_2fr]">
        <div>
          <p className="text-sm font-medium text-stone-500">FAQ</p>
          <h2 className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">Questions teams ask first.</h2>
        </div>
        <div className="divide-y divide-stone-200 border-y border-stone-200">
          {FAQS.map((f) => (
            // <details> opens and closes with no JavaScript, and works with keyboard and screen readers
            <details key={f.q} className="group py-5">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-4 font-medium">
                {f.q}
                <span className="text-stone-400 transition group-open:rotate-45">+</span>
              </summary>
              <p className="mt-3 leading-relaxed text-stone-600">{f.a}</p>
            </details>
          ))}
        </div>
      </div>
    </section>
  );
}