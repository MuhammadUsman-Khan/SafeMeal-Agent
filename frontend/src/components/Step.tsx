import type { ReactNode } from "react";

export default function Step({ number, title, children }: { number: number; title: string; children: ReactNode }) {
  return (
    <section className="card">
      <h2 className="mb-3 flex items-center gap-2 text-lg font-bold">
        <span className="grid size-7 place-items-center rounded-full bg-brand text-sm text-white" aria-hidden>{number}</span>
        {title}
      </h2>
      {children}
    </section>
  );
}
