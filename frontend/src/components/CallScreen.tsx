import { useEffect, useRef, useState } from "react";
import { useCall } from "../hooks/useCall";
import { useRecorder } from "../hooks/useRecorder";
import type { JoinInfo } from "../lib/types";
import { TalkButton } from "./TalkButton";

interface Props {
  join: JoinInfo;
  languages: Record<string, string>;
  onLeave: () => void;
}

export function CallScreen({ join, languages, onLeave }: Props) {
  const call = useCall(join);
  const recorder = useRecorder(call.sendClip);
  const [copied, setCopied] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  const canTalk = call.connected && call.other !== null;
  const { start, stop, release } = recorder;

  // Keep the newest bubble in view.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [call.chat.length]);

  // Hold Space to talk (desktop).
  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.code !== "Space" || e.repeat) return;
      e.preventDefault();
      if (canTalk && !call.busy) void start();
    };
    const up = (e: KeyboardEvent) => {
      if (e.code === "Space") stop();
    };
    window.addEventListener("keydown", down);
    window.addEventListener("keyup", up);
    return () => {
      window.removeEventListener("keydown", down);
      window.removeEventListener("keyup", up);
    };
  }, [canTalk, call.busy, start, stop]);

  // Turn the mic off when this screen goes away.
  useEffect(() => release, [release]);

  const copyInvite = async () => {
    await navigator.clipboard.writeText(`${location.origin}/dashboard/demo?room=${join.room}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const langName = (code?: string) => (code ? languages[code] ?? code : "");
  const error = recorder.micError ?? call.error ?? (call.closed ? "Disconnected from server." : null);

  return (
    <div className="mx-auto flex h-dvh max-w-md flex-col px-5">
      {/* Header */}
      <header className="flex items-center justify-between py-5">
        <div>
          <p className="text-xs uppercase tracking-wider text-stone-400">Room</p>
          <p className="font-mono text-xl tracking-widest">{join.room}</p>
        </div>
        <div className="flex gap-2">
          <button type="button" onClick={copyInvite}
            className="rounded-full px-4 py-2 text-sm ring-1 ring-stone-200 transition hover:bg-white">
            {copied ? "Copied" : "Invite"}
          </button>
          <button type="button" onClick={() => { release(); onLeave(); }}
            className="rounded-full px-4 py-2 text-sm text-red-600 ring-1 ring-stone-200 transition hover:bg-red-50">
            Leave
          </button>
        </div>
      </header>

      {/* Who's here */}
      <div className="flex items-center gap-2 text-sm">
        <span className="rounded-full bg-stone-900 px-3 py-1 text-white">You · {langName(join.lang)}</span>
        <span className="text-stone-300">⇄</span>
        {call.other ? (
          <span className="rounded-full bg-white px-3 py-1 ring-1 ring-stone-200">
            {call.other.name} · {langName(call.other.lang)}
          </span>
        ) : (
          <span className="animate-pulse text-stone-400">waiting…</span>
        )}
      </div>

      {/* Chat */}
      <div className="mt-4 flex flex-1 flex-col gap-3 overflow-y-auto py-2">
        {call.chat.length === 0 && (
          <p className="m-auto max-w-60 text-center text-sm leading-relaxed text-stone-400">
            Hold the button and speak in {langName(join.lang)}.
            {call.other && ` ${call.other.name} will hear it in ${langName(call.other.lang)}.`}
          </p>
        )}

        {call.chat.map((m) => (
          <div key={m.id}
            className={`max-w-[85%] rounded-3xl px-4 py-3 ${m.mine
              ? "self-end rounded-br-md bg-stone-900 text-white"
              : "self-start rounded-bl-md bg-white ring-1 ring-stone-200"}`}>
            <p className="text-[15px] leading-snug">{m.main}</p>
            {m.sub && m.sub !== m.main && (
              <p className={`mt-1 text-xs ${m.mine ? "text-stone-400" : "text-stone-500"}`}>{m.sub}</p>
            )}
            <div className="mt-1.5 flex items-center gap-3 text-[11px] text-stone-400">
              {m.timings?.total_ms !== undefined && (
                <span title={`STT ${m.timings.stt_ms} ms · translate ${m.timings.translate_ms} ms · voice ${m.timings.tts_ms} ms`}>
                    {(m.timings.total_ms / 1000).toFixed(1)}s
                </span>
            )}
              {m.audioUrl && (
                <button type="button" onClick={() => call.replay(m.audioUrl!)} className="hover:text-stone-700">
                  ▶ replay
                </button>
              )}                                
            </div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Error toast */}
      <div className="h-6 text-center text-sm text-red-600">{error}</div>

      {/* Talk */}
      <div className="pb-8 pt-2">
        <TalkButton
          disabled={!canTalk}
          recording={recorder.recording}
          busy={call.busy}
          onStart={() => void start()}
          onStop={stop}
        />
      </div>
    </div>
  );
}