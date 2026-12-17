export type Role = "driver" | "customer";

export interface Person {
  id: string;
  role: Role;
  lang: string;
  name: string;
}

export interface Timings {
  stt_ms?: number;
  translate_ms?: number;
  tts_ms?: number;
  total_ms?: number;
}

/** Every message the backend can send. `type` tells TypeScript which shape it is. */
export type ServerMessage =
  | { type: "welcome"; you: Person; room: string }
  | { type: "presence"; participants: Person[] }
  | { type: "processing" }
  | { type: "error"; message: string }
  | {
      type: "heard";
      from: Person;
      original: string;
      source_lang: string;
      translated: string;
      target_lang: string;
      audio_b64: string;
      timings: Timings;
    }
  | {
      type: "said";
      original: string;
      source_lang: string;
      translations: { lang: string; text: string }[];
      timings: Timings;
    };

/** One bubble in the chat. */
export interface ChatItem {
  id: string;
  mine: boolean;
  main: string;      // big text: what this user understands
  sub: string;       // small text: the other language
  audioUrl?: string; // translated voice, for replay
  timings?: Timings;
}

export interface JoinInfo {
  room: string;
  role: Role;
  lang: string;
  name: string;
}

export interface Org {
  id: string;
  name: string;
  plan: string;
  trial_ends_at: string | null;
}

export interface User {
  id: string;
  email: string;
  role: string;
  email_verified: boolean;
  org: Org;
}

export interface ApiKey {
  id: string;
  name: string;
  prefix: string;
  created_at: string;
  last_used_at: string | null;
  revoked_at: string | null;
}

export interface UsageSummary {
  days: number;
  month_minutes: number;
  totals: { minutes: number; turns: number; p50_latency_ms: number | null; p95_latency_ms: number | null };
  by_day: { day: string; minutes: number; turns: number }[];
  by_pair: { source_lang: string; target_lang: string; minutes: number; turns: number }[];
  by_key: { key_id: string | null; name: string; prefix: string | null; minutes: number; turns: number }[];
}

export interface Quota {
  plan: string;
  plan_name: string;
  period: "trial" | "month";
  used_minutes: number;
  included_minutes: number | null;
  limit_minutes: number | null;
  allowed: boolean;
  reason: string | null;
  trial_ends_at: string | null;
}