import type { ReactNode } from "react";

interface LayoutProps {
  title: string;
  subtitle: string;
  children: ReactNode;
  footer: ReactNode;
}

export function AuthLayout({ title, subtitle, children, footer }: LayoutProps) {
  return (
    <div className="mx-auto flex min-h-dvh max-w-sm flex-col justify-center px-6 py-10">
      <p className="text-sm font-semibold tracking-tight">Vaani</p>
      <h1 className="mt-6 text-3xl font-semibold tracking-tight">{title}</h1>
      <p className="mt-2 text-stone-500">{subtitle}</p>
      <div className="mt-8">{children}</div>
      <p className="mt-6 text-center text-sm text-stone-500">{footer}</p>
    </div>
  );
}

interface FieldProps {
  label: string;
  type?: string;
  value: string;
  onChange: (v: string) => void;
  autoComplete?: string;
  hint?: string;
}

export function Field({ label, type = "text", value, onChange, autoComplete, hint }: FieldProps) {
  return (
    <label className="block">
      <span className="text-sm text-stone-600">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        autoComplete={autoComplete}
        required
        className="mt-1.5 w-full rounded-xl bg-white px-4 py-3 ring-1 ring-stone-200 outline-none transition focus:ring-2 focus:ring-stone-900"
      />
      {hint && <span className="mt-1 block text-xs text-stone-400">{hint}</span>}
    </label>
  );
}

export function SubmitButton({ busy, children }: { busy: boolean; children: ReactNode }) {
  return (
    <button
      type="submit"
      disabled={busy}
      className="w-full rounded-xl bg-stone-900 py-3.5 font-medium text-white transition hover:bg-stone-800 disabled:opacity-60"
    >
      {busy ? "Please wait…" : children}
    </button>
  );
}