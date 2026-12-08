import { useState } from "react";
import type { FormEvent } from "react";
import { Link, Navigate, useLocation } from "react-router";
import { useAuth } from "../auth/AuthContext";
import { AuthLayout, Field, SubmitButton } from "../components/AuthLayout";

export default function Login() {
  const { login, user } = useAuth();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from ?? "/dashboard";

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // Already logged in (or just logged in): go where they were heading.
  if (user) return <Navigate to={from} replace />;

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault(); // stop the browser's default full-page form submit
    setError(null);
    setBusy(true);
    try {
      await login(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  };

  return (
    <AuthLayout
      title="Welcome back"
      subtitle="Log in to manage your API keys and usage."
      footer={<>New here? <Link to="/signup" className="font-medium text-stone-900 underline-offset-4 hover:underline">Start a free trial</Link></>}
    >
      <form onSubmit={onSubmit} className="space-y-4">
        <Field label="Work email" type="email" value={email} onChange={setEmail} autoComplete="email" />
        <Field label="Password" type="password" value={password} onChange={setPassword} autoComplete="current-password" />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <SubmitButton busy={busy}>Log in</SubmitButton>
      </form>
    </AuthLayout>
  );
}