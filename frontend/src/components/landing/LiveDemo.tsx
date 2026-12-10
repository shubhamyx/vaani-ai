import { useEffect, useRef, useState } from "react";
import { DEMO } from "../../data/demo";
import { LANG_NAME, type DemoRole, type DemoScenario } from "../../data/demoTypes";

type Step = "speaking" | "translating" | "hearing";
type PhoneState = "idle" | "speaking" | "hearing";
interface Phase {
  turn: number;
  step: Step;
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const secs = (ms: number) => `${(ms / 1000).toFixed(1)} s`;
const lang = (code: string) => LANG_NAME[code] ?? code;

/** Five bars that bounce while someone is speaking or hearing. */
function Bars({ on }: { on: boolean }) {
  return (
    <div className="flex h-6 items-center gap-1">
      {[0.5, 0.9, 0.6, 1, 0.7].map((h, i) => (
        <span key={i}
          className={`w-1 rounded-full bg-current ${on ? "animate-pulse" : "opacity-30"}`}
          style={{ height: `${on ? h * 100 : 25}%`, animationDelay: `${i * 120}ms` }} />
      ))}
    </div>
  );
}

function Phone({ name, langCode, role, state, line }: {
  name: string; langCode: string; role: DemoRole; state: PhoneState; line: string | null;
}) {
  const live = state !== "idle";
  const status = state === "speaking" ? "Speaking" : state === "hearing" ? `Hearing in ${lang(langCode)}` : "On call";

  return (
    <div className={`rounded-[2.25rem] bg-stone-900 p-2 shadow-xl transition duration-300
      ${live ? "ring-4 ring-amber-300/70" : "ring-1 ring-black/5"}`}>
      <div className="flex min-h-[380px] flex-col items-center rounded-[1.85rem] bg-linear-to-b from-stone-800 to-stone-950 px-5 pb-5 pt-10 text-white">
        <div className={`grid size-16 place-items-center rounded-full text-2xl font-semibold
          ${role === "rider" ? "bg-amber-300 text-stone-900" : "bg-stone-100 text-stone-900"}`}>
          {name[0]}
        </div>
        <p className="mt-4 text-xl font-semibold">{name}</p>
        <p className="text-sm text-stone-400">{role === "rider" ? "Rider" : "Customer"} · {lang(langCode)}</p>

        <div className={`mt-6 transition ${live ? "text-amber-300" : "text-stone-600"}`}>
          <Bars on={live} />
        </div>
        <p className="mt-2 text-xs uppercase tracking-wider text-stone-400">{status}</p>

        <div className={`mt-auto min-h-[76px] w-full rounded-2xl px-4 py-3 text-[15px] leading-snug transition
          ${live ? "bg-white/15" : "bg-white/5"}`}>
          {line ?? <span className="text-stone-600">…</span>}
        </div>
      </div>
    </div>
  );
}

function PipelineCard({ scenario, phase }: { scenario: DemoScenario; phase: Phase | null }) {
  const t = scenario.turns[phase?.turn ?? 0];
  const working = phase?.step === "translating";
  const rows: [string, number][] = [
    ["Speech to text", t.timings.stt_ms],
    ["Translate", t.timings.translate_ms],
    ["Voice", t.timings.tts_ms],
  ];

  return (
    <div className={`rounded-3xl bg-white p-5 text-sm shadow-sm ring-1 transition
      ${working ? "ring-2 ring-amber-400" : "ring-stone-200"}`}>
      <p className="text-center font-medium">{lang(t.fromLang)} → {lang(t.toLang)}</p>
      <dl className="mt-4 space-y-2 font-mono text-xs">
        {rows.map(([label, ms]) => (
          <div key={label} className="flex justify-between gap-4">
            <dt className="text-stone-500">{label}</dt>
            <dd>{secs(ms)}</dd>
          </div>
        ))}
        <div className="flex justify-between gap-4 border-t border-stone-100 pt-2 font-semibold">
          <dt>Total</dt>
          <dd>{secs(t.timings.total_ms)}</dd>
        </div>
      </dl>
      <p className="mt-3 text-center text-[11px] text-stone-400">measured on this turn</p>
    </div>
  );
}

export function LiveDemo() {
  const [scenarioId, setScenarioId] = useState(DEMO[0]?.id ?? "");
  const [phase, setPhase] = useState<Phase | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const runRef = useRef(0); // each playback run gets a number; a newer run cancels older ones

  const scenario = DEMO.find((s) => s.id === scenarioId) ?? DEMO[0];

  // Stop audio when the visitor leaves the page.
  useEffect(() => () => {
    runRef.current++;
    audioRef.current?.pause();
  }, []);

  const stop = () => {
    runRef.current++;
    audioRef.current?.pause();
    setPhase(null);
  };

  /** Plays one clip; resolves when it ends, fails or is interrupted. */
  const play = (src: string) =>
    new Promise<void>((resolve) => {
      audioRef.current?.pause();
      const audio = new Audio(src);
      audioRef.current = audio;
      audio.onended = () => resolve();
      audio.onerror = () => resolve();
      audio.onpause = () => resolve();
      audio.play().catch(() => resolve());
    });

  /** Plays the given turns in order: speaker's voice, a beat, then the translation. */
  const run = async (turnIndexes: number[]) => {
    const myRun = ++runRef.current;
    const alive = () => runRef.current === myRun;
    for (const i of turnIndexes) {
      const t = scenario.turns[i];
      setPhase({ turn: i, step: "speaking" });
      await play(t.originalAudio);
      if (!alive()) return;
      setPhase({ turn: i, step: "translating" });
      await sleep(700); // a visual beat only; the real timings are in the card
      if (!alive()) return;
      setPhase({ turn: i, step: "hearing" });
      await play(t.translatedAudio);
      if (!alive()) return;
      await sleep(300);
      if (!alive()) return;
    }
    setPhase(null);
  };

  const phoneProps = (role: DemoRole): { state: PhoneState; line: string | null } => {
    if (!phase) return { state: "idle", line: null };
    const t = scenario.turns[phase.turn];
    if (t.speaker === role) {
      return { state: phase.step === "speaking" ? "speaking" : "idle", line: t.original };
    }
    return phase.step === "hearing" ? { state: "hearing", line: t.translated } : { state: "idle", line: null };
  };

  if (!scenario) return null;

  return (
    <section id="demo" className="scroll-mt-20">
      <div className="mx-auto max-w-6xl px-6 py-20">
        <p className="text-sm font-medium text-stone-500">Live demo</p>
        <h2 className="mt-2 max-w-xl text-3xl font-semibold tracking-tight sm:text-4xl">Hear a real call.</h2>
        <p className="mt-3 max-w-2xl text-stone-600">
          Both voices are generated, but every transcript, translation and timing below is real output from
          the same pipeline your servers call.
        </p>

        <div className="mt-10 rounded-[2.5rem] bg-linear-to-b from-amber-50 via-stone-100 to-stone-200/60 p-4 ring-1 ring-stone-200 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-1 rounded-full bg-white/70 p-1 ring-1 ring-stone-200">
              {DEMO.map((s) => (
                <button key={s.id} type="button"
                  onClick={() => { stop(); setScenarioId(s.id); }}
                  className={`rounded-full px-4 py-1.5 text-sm transition
                    ${s.id === scenario.id ? "bg-stone-900 text-white" : "text-stone-600 hover:text-stone-900"}`}>
                  {s.label}
                </button>
              ))}
            </div>
            <button type="button"
              onClick={() => (phase ? stop() : void run(scenario.turns.map((_, i) => i)))}
              className="rounded-full bg-stone-900 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-stone-800">
              {phase ? "Stop" : "▶  Play the call"}
            </button>
          </div>

          <div className="mt-8 grid items-center gap-6 md:grid-cols-[1fr_200px_1fr]">
            <Phone name={scenario.rider.name} langCode={scenario.rider.lang} role="rider" {...phoneProps("rider")} />
            <PipelineCard scenario={scenario} phase={phase} />
            <Phone name={scenario.customer.name} langCode={scenario.customer.lang} role="customer" {...phoneProps("customer")} />
          </div>

          <ol className="mt-8 space-y-1">
            {scenario.turns.map((t, i) => {
              const who = t.speaker === "rider" ? scenario.rider : scenario.customer;
              return (
                <li key={i}>
                  <button type="button" onClick={() => void run([i])}
                    className={`grid w-full gap-1 rounded-2xl px-4 py-3 text-left text-sm transition sm:grid-cols-[120px_1fr_1fr] sm:gap-4
                      ${phase?.turn === i ? "bg-white shadow-sm" : "hover:bg-white/60"}`}>
                    <span className="font-medium">▶ {who.name}</span>
                    <span>{t.original}</span>
                    <span className="text-stone-500">{t.translated}</span>
                  </button>
                </li>
              );
            })}
          </ol>
          <p className="mt-4 text-center text-xs text-stone-500">Turn your sound on. Click any line to replay just that turn.</p>
        </div>
      </div>
    </section>
  );
}