import { useState } from "react";
import type { JoinInfo, Role } from "../lib/types";

interface Props {
  languages: Record<string, string>;
  onJoin: (info: JoinInfo) => void;
}

const randomRoom = () => Math.random().toString(36).slice(2, 6).toUpperCase();

export function JoinScreen({ languages, onJoin }: Props) {
  // If opened from an invite link (?room=AB12), pre-fill that room.
  const invited = new URLSearchParams(location.search).get("room");
  const [room, setRoom] = useState(invited ?? randomRoom());
  const [role, setRole] = useState<Role>(invited ? "customer" : "driver");
  const [lang, setLang] = useState("hi-IN");
  const [name, setName] = useState("");

  const submit = () => {
    if (!room.trim()) return;
    onJoin({ room: room.trim().toUpperCase(), role, lang, name: name.trim() });
  };

  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col justify-center px-6 py-10">
      <h1 className="text-4xl font-semibold tracking-tight">Vaani</h1>
      <p className="mt-2 text-stone-500">Speak your language. They hear theirs.</p>

      <div className="mt-10 space-y-7">
        {/* Role */}
        <div className="grid grid-cols-2 rounded-2xl bg-stone-200/60 p-1">
          {(["driver", "customer"] as const).map((r) => (
            <button
              key={r}
              type="button"
              onClick={() => setRole(r)}
              className={`rounded-xl py-2.5 text-sm font-medium transition
                ${role === r ? "bg-white text-stone-900 shadow-sm" : "text-stone-500"}`}
            >
              {r === "driver" ? "Driver" : "Customer"}
            </button>
          ))}
        </div>

        {/* Language */}
        <div>
          <p className="mb-3 text-sm text-stone-500">I speak</p>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(languages).map(([code, label]) => (
              <button
                key={code}
                type="button"
                onClick={() => setLang(code)}
                className={`rounded-2xl px-4 py-4 text-left text-lg transition
                  ${lang === code ? "bg-stone-900 text-white" : "bg-white text-stone-800 ring-1 ring-stone-200 hover:ring-stone-300"}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Name + room */}
        <div className="grid grid-cols-[1fr_auto] gap-2">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Your name (optional)"
            maxLength={30}
            className="rounded-2xl bg-white px-4 py-3 ring-1 ring-stone-200 outline-none focus:ring-stone-400"
          />
          <input
            value={room}
            onChange={(e) => setRoom(e.target.value.toUpperCase())}
            maxLength={8}
            aria-label="Room code"
            className="w-24 rounded-2xl bg-white px-4 py-3 text-center font-mono tracking-widest ring-1 ring-stone-200 outline-none focus:ring-stone-400"
          />
        </div>

        <button
          type="button"
          onClick={submit}
          className="w-full rounded-2xl bg-stone-900 py-4 font-medium text-white transition hover:bg-stone-800 active:scale-[0.99]"
        >
          Join call
        </button>
      </div>
    </div>
  );
}