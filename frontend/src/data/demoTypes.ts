export type DemoRole = "rider" | "customer";

export interface DemoPerson {
  name: string;
  lang: string; // e.g. "kn-IN"
}

export interface DemoTimings {
  stt_ms: number;
  translate_ms: number;
  tts_ms: number;
  total_ms: number;
}

export interface DemoTurn {
  speaker: DemoRole;
  original: string;   // what the pipeline heard
  translated: string; // what the other person heard
  fromLang: string;
  toLang: string;
  originalAudio: string;
  translatedAudio: string;
  timings: DemoTimings;
}

export interface DemoScenario {
  id: string;
  label: string;
  rider: DemoPerson;
  customer: DemoPerson;
  turns: DemoTurn[];
}

export const LANG_NAME: Record<string, string> = {
  "hi-IN": "हिन्दी",
  "kn-IN": "ಕನ್ನಡ",
  "en-IN": "English",
  "ta-IN": "தமிழ்",
  "te-IN": "తెలుగు",
};