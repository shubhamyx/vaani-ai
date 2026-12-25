import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../lib/api";
import type { ChatItem, JoinInfo, Person, ServerMessage } from "../lib/types";

let nextId = 0;
const newId = () => `m${++nextId}`;

/** The server sends audio as base64 text; turn it into a playable URL. */
function wavUrlFromBase64(b64: string): string {
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  return URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
}

/** Plays a clip and resolves when it finishes (or fails), so clips can queue. */
function playAudio(url: string): Promise<void> {
  return new Promise((resolve) => {
    const audio = new Audio(url);
    audio.onended = () => resolve();
    audio.onerror = () => resolve();
    audio.play().catch(() => resolve());
  });
}

export function useCall(join: JoinInfo) {
  const [connected, setConnected] = useState(false);
  const [closed, setClosed] = useState(false);
  const [me, setMe] = useState<Person | null>(null);
  const [people, setPeople] = useState<Person[]>([]);
  const [chat, setChat] = useState<ChatItem[]>([]);
  const [busy, setBusy] = useState(false); // my clip is being translated
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  // Chain of playbacks: a new clip waits for the previous one to finish.
  const playChain = useRef<Promise<void>>(Promise.resolve());

  const enqueuePlay = useCallback((url: string) => {
    playChain.current = playChain.current.then(() => playAudio(url));
  }, []);

  useEffect(() => {
    let ws: WebSocket | null = null;
    let cancelled = false;

    // StrictMode (dev only) mounts, unmounts and re-mounts instantly.
    // Connecting one tick later means the throwaway first mount is cancelled
    // before it opens a socket, so no ghost connection is left on the server.
    const timer = window.setTimeout(async () => {
      // A WebSocket can't refresh an expired session by itself. This call does
      // it if needed, so the access cookie is fresh when the socket connects.
      await api("/api/auth/me").catch(() => {});
      if (cancelled) return;

      const proto = location.protocol === "https:" ? "wss" : "ws";
      const qs = new URLSearchParams({ role: join.role, lang: join.lang, name: join.name });
      ws = new WebSocket(`${proto}://${location.host}/ws/${encodeURIComponent(join.room)}?${qs}`);
      wsRef.current = ws;

      ws.onopen = () => setConnected(true);
      ws.onclose = () => {
        setConnected(false);
        setClosed(true);
        setBusy(false);
      };
      ws.onmessage = (event) => {
        const msg = JSON.parse(event.data) as ServerMessage;
        switch (msg.type) {
          case "welcome":
            setMe(msg.you);
            break;
          case "presence":
            setPeople(msg.participants);
            break;
          case "processing":
            setBusy(true);
            break;
          case "error":
            setBusy(false);
            setError(msg.message);
            break;
          case "said":
            setBusy(false);
            setChat((c) => [
              ...c,
              { id: newId(), mine: true, main: msg.original, sub: msg.translations[0]?.text ?? "", timings: msg.timings },
            ]);
            break;
          case "heard": {
            const url = wavUrlFromBase64(msg.audio_b64);
            setChat((c) => [
              ...c,
              { id: newId(), mine: false, main: msg.translated, sub: msg.original, audioUrl: url, timings: msg.timings },
            ]);
            enqueuePlay(url);
            break;
          }
        }
      };
    }, 0);

    return () => {
      cancelled = true;                // stops a connect that's waiting on /me
      window.clearTimeout(timer);      // cancels the connect if it hasn't started yet
      if (ws) {
        ws.onclose = null;
        ws.onmessage = null;
        ws.close();
      }
    };
  }, [join, enqueuePlay]);

  // Errors fade away after 4 seconds.
  useEffect(() => {
    if (!error) return;
    const t = setTimeout(() => setError(null), 4000);
    return () => clearTimeout(t);
  }, [error]);

  const sendClip = useCallback((clip: Blob) => {
    const ws = wsRef.current;
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(clip);
      setBusy(true);
    }
  }, []);

  const other = people.find((p) => p.id !== me?.id) ?? null;

  return { connected, closed, me, other, chat, busy, error, sendClip, replay: enqueuePlay };
}