import type { ReactNode } from "react";
import { SITE } from "../../lib/site";
import { Footer } from "./Footer";
import { Nav } from "./Nav";

export function LegalLayout({ title, children }: { title: string; children: ReactNode }) {
  return (
    <>
      <Nav />
      <main className="mx-auto max-w-2xl px-6 py-16">
        <h1 className="text-4xl font-semibold tracking-tight">{title}</h1>
        <p className="mt-3 text-sm text-stone-500">Last updated {SITE.legalUpdated}</p>
        <div className="mt-10 space-y-8 leading-relaxed text-stone-700">{children}</div>
      </main>
      <Footer />
    </>
  );
}

export function LegalSection({ heading, children }: { heading: string; children: ReactNode }) {
  return (
    <section>
      <h2 className="text-lg font-semibold text-stone-900">{heading}</h2>
      <div className="mt-2 space-y-3">{children}</div>
    </section>
  );
}