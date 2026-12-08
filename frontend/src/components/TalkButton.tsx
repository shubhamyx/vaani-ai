interface Props {
  disabled: boolean;
  recording: boolean;
  busy: boolean;
  onStart: () => void;
  onStop: () => void;
}

export function TalkButton({ disabled, recording, busy, onStart, onStop }: Props) {
  const label = recording
    ? "Listening… release to send"
    : busy
      ? "Translating…"
      : disabled
        ? "Waiting for the other person"
        : "Hold to talk";

  return (
    <div className="flex flex-col items-center gap-3">
      <button
        type="button"
        disabled={disabled || busy}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId); // keep tracking if finger slides off
          onStart();
        }}
        onPointerUp={onStop}
        onPointerCancel={onStop}
        onContextMenu={(e) => e.preventDefault()} // no long-press menu on phones
        className={`relative grid size-24 place-items-center rounded-full select-none touch-none
          transition-all duration-150 disabled:cursor-not-allowed disabled:bg-stone-200
          ${recording ? "scale-95 bg-red-500" : "bg-stone-900 hover:bg-stone-800"}`}
      >
        {recording && <span className="absolute inset-0 animate-ping rounded-full bg-red-500/30" />}
        {busy ? (
          <span className="size-7 animate-spin rounded-full border-2 border-stone-400 border-t-transparent" />
        ) : (
          <svg viewBox="0 0 24 24" className="size-8 fill-none stroke-white" strokeWidth={1.8} strokeLinecap="round">
            <rect x="9" y="3" width="6" height="11" rx="3" />
            <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
          </svg>
        )}
      </button>
      <span className="text-sm text-stone-500">{label}</span>
      <span className="hidden text-xs text-stone-400 sm:block">or hold Space</span>
    </div>
  );
}