import { useEffect, useState } from "react";
import { Link } from "react-router";
import { CallScreen } from "../components/CallScreen";
import { JoinScreen } from "../components/JoinScreen";
import { api } from "../lib/api";
import type { JoinInfo } from "../lib/types";

export default function Demo() {
  const [languages, setLanguages] = useState<Record<string, string>>({});
  const [join, setJoin] = useState<JoinInfo | null>(null);

  useEffect(() => {
    api<Record<string, string>>("/api/languages")
      .then(setLanguages)
      .catch(() => setLanguages({}));
  }, []);

  if (join) {
    return <CallScreen join={join} languages={languages} onLeave={() => setJoin(null)} />;
  }

  return (
    <div className="relative">
      <Link to="/dashboard" className="absolute left-6 top-6 text-sm text-stone-500 hover:text-stone-900">
        ← Dashboard
      </Link>
      <JoinScreen languages={languages} onJoin={setJoin} />
    </div>
  );
}