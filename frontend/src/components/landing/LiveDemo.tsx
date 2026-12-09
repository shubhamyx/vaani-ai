import { useEffect, useRef, useState } from "react";

interface Turn {
  id: string;
  who: string;
  fromLang: string;
  toLang: string;
  original: string;
  translated: string;
  originalAudio: string;
  translatedAudio: string;
}

const LANG: Record<string, string> = {
  "hi-IN": "हिन्दी", "kn-IN": "ಕನ್ನಡ", "en-IN": "English", "ta-IN": "தமிழ்", "te-IN": "తెలుగు",
};

function PlayButton({ active, onClick, label }: { active: boolean; onClick: () => void; label: string }) {
  return (
    <button type="button" onClick={onClick} aria-label={label}
      className={`grid size-9 shrink-0 place-items-center rounded-full transition
        ${active ? "bg-stone-900 text-white" : "bg-white text-stone-700 ring-1 ring-stone-200 hover:ring-stone-400"}`}>
      {active ? (
        <span className="flex h-3 items-end gap-0.5">
          <span className="w-0.5 animate-pulse bg-current" style={{ height: "60%" }} />
          <span className="w-0.5 animate-pulse bg-current" style={{ height: "100%", animationDelay: "150ms" }} />
          <span className="w-0.5 animate-pulse bg-current" style={{ height: "40%", animationDelay: "300ms" }} />
        </span>
      ) : (
        <svg viewBox="0 0 24 24" className="ml-0.5 size-3.5 fill-current"><path d="M7 4.5v15l12-7.5z" /></svg>
      )}
    </button>
  );
}

export function LiveDemo() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [playing, setPlaying] = useState<string | null>(null); // e.g. "t1:translated"
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const stopRef = useRef(false); // tells "Play the call" to stop its loop

  useEffect(() => {
    fetch("/demo/demo.json")
      .then((r) => r.json())
      .then(setTurns)
      .catch(() => setTurns([]));
  }, []);

  // Stop audio if the visitor navigates away mid-playback.
  useEffect(() => () => {
    stopRef.current = true;
    audioRef.current?.pause();
  }, []);

  /** Plays one clip; resolves when it ends, fails, or is interrupted. */
  const play = (src: string, key: string) =>
    new Promise<void>((resolve) => {
      audioRef.current?.pause();
      const audio = new Audio(src);
      audioRef.current = audio;
      setPlaying(key);
      const done = () => {
        setPlaying((p) => (p === key ? null : p));
        resolve();
      };
      audio.onended = done;
      audio.onerror = done;
      audio.onpause = done;
      audio.play().catch(done);
    });

  const playOne = (src: string, key: string) => {
    stopRef.current = true; // a single click cancels "Play the call"
    void play(src, key);
  };

  const playAll = async () => {
    stopRef.current = false;
    for (const t of turns) {
      if (stopRef.current) return;
      await play(t.originalAudio, `${t.id}:original`);
      if (stopRef.current) return;
      await play(t.translatedAudio, `${t.id}:translated`);
    }
  };

  const stop = () => {
    stopRef.current = true;
    audioRef.current?.pause();
    setPlaying(null);
  };

  return (
    <section id="demo" className="scroll-mt-20">
      <div className="mx-auto max-w-6xl px-6 py-20">
        <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-sm font-medium text-stone-500">Live demo</p>
            <h2 className="mt-2 max-w-xl text-3xl font-semibold tracking-tight sm:text-4xl">
              Hear a real call.
            </h2>
            <p className="mt-3 max-w-xl text-stone-600">
              Every line below was spoken, translated and spoken again by the same pipeline your servers call.
              Nothing is re-recorded.
            </p>
          </div>
          <button type="button" onClick={playing ? stop : playAll} disabled={turns.length === 0}
            className="self-start rounded-full bg-stone-900 px-6 py-3 font-medium text-white transition hover:bg-stone-800 disabled:opacity-50 md:self-auto">
            {playing ? "Stop" : "▶  Play the call"}
          </button>
        </div>

        <div className="mt-10 divide-y divide-stone-100 rounded-3xl bg-white ring-1 ring-stone-200">
          {turns.length === 0 && <p className="p-6 text-sm text-stone-400">Loading demo…</p>}
          {turns.map((t) => {
            const active = playing?.startsWith(`${t.id}:`) ?? false;
            return (
              <div key={t.id}
                className={`grid gap-4 p-5 transition sm:p-6 md:grid-cols-[120px_1fr_auto_1fr] md:items-center
                  ${active ? "bg-amber-50/60" : ""}`}>
                <div>
                  <p className="font-medium">{t.who}</p>
                  <p className="text-sm text-stone-500">speaks {LANG[t.fromLang] ?? t.fromLang}</p>
                </div>

                <div className="flex items-center gap-3">
                  <PlayButton active={playing === `${t.id}:original`} label={`Play ${t.who} original`}
                    onClick={() => playOne(t.originalAudio, `${t.id}:original`)} />
                  <p className="text-[15px]">{t.original}</p>
                </div>

                <span className="hidden text-stone-300 md:block">→</span>

                <div className="flex items-center gap-3">
                  <PlayButton active={playing === `${t.id}:translated`} label={`Play ${t.who} translated`}
                    onClick={() => playOne(t.translatedAudio, `${t.id}:translated`)} />
                  <div>
                    <p className="text-[15px]">{t.translated}</p>
                    <p className="text-xs text-stone-400">heard in {LANG[t.toLang] ?? t.toLang}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}