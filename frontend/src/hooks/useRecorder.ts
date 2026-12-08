import { useCallback, useRef, useState } from "react";

// Browsers record different formats. Use the first one this browser supports.
const MIME_TYPES = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/mp4"];
const MAX_MS = 29_000; // Sarvam accepts max 30 s per clip
const MIN_MS = 400;    // shorter = accidental tap, ignore it

/** Push-to-talk: start() when the button goes down, stop() when it comes up. */
export function useRecorder(onClip: (clip: Blob) => void) {
  const [recording, setRecording] = useState(false);
  const [micError, setMicError] = useState<string | null>(null);

  const streamRef = useRef<MediaStream | null>(null);     // mic, asked for once
  const recorderRef = useRef<MediaRecorder | null>(null);
  const pressedRef = useRef(false);                       // is the button held?
  const timerRef = useRef<number | undefined>(undefined);

  const stop = useCallback(() => {
    pressedRef.current = false;
    window.clearTimeout(timerRef.current);
    if (recorderRef.current?.state === "recording") recorderRef.current.stop();
    setRecording(false);
  }, []);

  const start = useCallback(async () => {
    if (pressedRef.current) return;
    pressedRef.current = true;

    try {
      if (!streamRef.current) {
        streamRef.current = await navigator.mediaDevices.getUserMedia({
          audio: { echoCancellation: true, noiseSuppression: true },
        });
      }
    } catch {
      pressedRef.current = false;
      setMicError("Microphone blocked. Allow mic access in the browser and try again.");
      return;
    }
    // User let go while the permission popup was open: don't start recording.
    if (!pressedRef.current) return;

    const mimeType = MIME_TYPES.find((m) => MediaRecorder.isTypeSupported(m));
    const recorder = new MediaRecorder(streamRef.current, mimeType ? { mimeType } : undefined);
    const chunks: Blob[] = [];
    const startedAt = Date.now();

    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunks.push(e.data);
    };
    recorder.onstop = () => {
      recorderRef.current = null;
      if (Date.now() - startedAt >= MIN_MS && chunks.length > 0) {
        onClip(new Blob(chunks, { type: recorder.mimeType }));
      }
    };

    recorder.start();
    recorderRef.current = recorder;
    setMicError(null);
    setRecording(true);
    timerRef.current = window.setTimeout(stop, MAX_MS); // auto-stop at the limit
  }, [onClip, stop]);

  /** Turn the mic off completely (when leaving the call). */
  const release = useCallback(() => {
    stop();
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
  }, [stop]);

  return { recording, micError, start, stop, release };
} 