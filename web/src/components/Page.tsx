export function PageHeader({ title, text }: { title: string; text: string }) {
  return (
    <header className="mb-8">
      <h1 className="font-display text-4xl font-semibold tracking-tight">{title}</h1>
      <p className="mt-2 max-w-xl leading-relaxed text-mute">{text}</p>
    </header>
  );
}

export function EmptyState({ text }: { text: string }) {
  return <p className="rounded-xl border border-dashed border-line px-6 py-10 text-center leading-relaxed text-mute">{text}</p>;
}
