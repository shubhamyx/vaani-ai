import { Link } from "react-router";

export function Footer() {
  return (
    <footer className="border-t border-stone-200/70">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 px-6 py-10 text-sm text-stone-500 sm:flex-row sm:items-center sm:justify-between">
        <p>© {new Date().getFullYear()} Vaani AI</p>
        <div className="flex gap-6">
          <Link to="/privacy" className="hover:text-stone-900">Privacy</Link>
          <Link to="/terms" className="hover:text-stone-900">Terms</Link>
          <a href="https://github.com/shubhamyx/vaani-ai" target="_blank" rel="noreferrer" className="hover:text-stone-900">
            GitHub
          </a>
        </div>
      </div>
    </footer>
  );
}