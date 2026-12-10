import { Link } from "react-router";
import { useAuth } from "../../auth/AuthContext";

const LINKS = [
  { to: "/#how", label: "How it works" },
  { to: "/#demo", label: "Demo" },
  { to: "/#developers", label: "Developers" },
  { to: "/#pricing", label: "Pricing" },
];

export function Nav() {
  const { user } = useAuth();

  return (
    <header className="sticky top-0 z-20 border-b border-stone-200/70 bg-stone-50/80 backdrop-blur">
      <nav className="mx-auto flex h-16 max-w-6xl items-center justify-between px-6">
        <Link to="/" className="text-lg font-semibold tracking-tight">Vaani</Link>

        <div className="hidden items-center gap-8 text-sm text-stone-600 md:flex">
          {LINKS.map((l) => (
            <Link key={l.to} to={l.to} className="transition hover:text-stone-900">{l.label}</Link>
          ))}
        </div>

        <div className="flex items-center gap-2 text-sm">
          {user ? (
            <Link to="/dashboard"
              className="rounded-full bg-stone-900 px-4 py-2 font-medium text-white transition hover:bg-stone-800">
              Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="rounded-full px-4 py-2 text-stone-700 transition hover:text-stone-900">
                Log in
              </Link>
              <Link to="/signup"
                className="rounded-full bg-stone-900 px-4 py-2 font-medium text-white transition hover:bg-stone-800">
                Start free trial
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}