import { useEffect, useState } from "react";
import { CallScreen } from "./components/CallScreen";
import { JoinScreen } from "./components/JoinScreen";
import type { JoinInfo } from "./lib/types";

export default function App() {
  const [languages, setLanguages] = useState<Record<string, string>>({});
  const [join, setJoin] = useState<JoinInfo | null>(null);

  useEffect(() => {
    fetch("/api/languages")
      .then((r) => r.json())
      .then(setLanguages)
      .catch(() => setLanguages({}));
  }, []);

  return (
    <div className="min-h-dvh bg-stone-50 text-stone-900 antialiased">
      {join ? (
        <CallScreen join={join} languages={languages} onLeave={() => setJoin(null)} />
      ) : (
        <JoinScreen languages={languages} onJoin={setJoin} />
      )}
    </div>
  );
}