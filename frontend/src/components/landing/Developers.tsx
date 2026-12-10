import { useState } from "react";

// Replace with the real host once deployed (Phase 4).
const HOST = "wss://YOUR_VAANI_HOST";

const SNIPPETS = {
  Python: `import asyncio, json, websockets

async def main():
    url = "${HOST}/ws/ORDER123?role=driver&lang=kn-IN"
    headers = {"x-api-key": "vk_live_..."}
    async with websockets.connect(url, additional_headers=headers) as ws:
        await ws.send(open("clip.ogg", "rb").read())   # driver speaks
        async for raw in ws:
            msg = json.loads(raw)
            if msg["type"] == "said":                  # translation delivered
                print(msg["translations"])

asyncio.run(main())`,
  "Node.js": `import WebSocket from "ws";
import { readFileSync } from "node:fs";

const ws = new WebSocket("${HOST}/ws/ORDER123?role=customer&lang=hi-IN", {
  headers: { "x-api-key": process.env.VAANI_KEY },
});

ws.on("message", (raw) => {
  const msg = JSON.parse(raw);
  if (msg.type === "heard") {
    playAudio(msg.audio_b64);   // the rider's words, spoken in Hindi
  }
});`,
} as const;

type Lang = keyof typeof SNIPPETS;

const EVENTS = [
  ["welcome", "You joined the room"],
  ["presence", "Who is in the call"],
  ["processing", "Your clip is being translated"],
  ["said", "What you said and what was delivered"],
  ["heard", "The other person's words, translated, with audio"],
  ["error", "Something went wrong, with a readable message"],
];

export function Developers() {
  const [lang, setLang] = useState<Lang>("Python");
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(SNIPPETS[lang]);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <section id="developers" className="scroll-mt-20 bg-stone-900 text-white">
      <div className="mx-auto grid max-w-6xl gap-12 px-6 py-20 lg:grid-cols-[1fr_1.4fr]">
        <div>
          <p className="text-sm font-medium text-stone-400">For developers</p>
          <h2 className="mt-2 text-3xl font-semibold tracking-tight sm:text-4xl">One WebSocket per person. That's the whole integration.</h2>
          <p className="mt-4 text-stone-400">
            Send audio as a binary message, get JSON events back. Same room code means same call.
            Rooms are isolated per company, and every connection is checked against your API key.
          </p>

          <dl className="mt-8 space-y-3 text-sm">
            {EVENTS.map(([name, desc]) => (
              <div key={name} className="flex gap-4">
                <dt className="w-24 shrink-0 font-mono text-amber-300">{name}</dt>
                <dd className="text-stone-400">{desc}</dd>
              </div>
            ))}
          </dl>
        </div>

        <div className="overflow-hidden rounded-3xl bg-stone-950 ring-1 ring-white/10">
          <div className="flex items-center justify-between border-b border-white/10 px-4">
            <div className="flex">
              {(Object.keys(SNIPPETS) as Lang[]).map((l) => (
                <button key={l} type="button" onClick={() => setLang(l)}
                  className={`border-b-2 px-3 py-3 text-sm transition
                    ${lang === l ? "border-amber-300 text-white" : "border-transparent text-stone-500 hover:text-stone-300"}`}>
                  {l}
                </button>
              ))}
            </div>
            <button type="button" onClick={copy} className="text-xs text-stone-400 hover:text-white">
              {copied ? "Copied" : "Copy"}
            </button>
          </div>
          <pre className="overflow-x-auto p-5 text-[13px] leading-relaxed text-stone-200">
            <code>{SNIPPETS[lang]}</code>
          </pre>
        </div>
      </div>
    </section>
  );
}