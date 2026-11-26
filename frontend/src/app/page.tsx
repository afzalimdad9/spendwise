
import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen items-center bg-slate-950 px-6 text-white">
      <section className="mx-auto w-full max-w-6xl py-24">
        <p className="text-sm font-bold tracking-[0.25em] text-emerald-400">PERSONAL FINANCE INTELLIGENCE</p>
        <h1 className="mt-6 max-w-4xl text-5xl font-bold tracking-tight sm:text-7xl">
          Understand your money.
          <span className="block text-emerald-400">Control your spending.</span>
        </h1>
        <p className="mt-7 max-w-2xl text-lg leading-8 text-slate-300">
          One clear place to track income, manage expenses, set meaningful budgets,
          and understand the habits shaping your financial future.
        </p>
        <div className="mt-10 flex flex-wrap gap-3">
          <Link href="/register" className="rounded-xl bg-emerald-400 px-6 py-3 font-semibold text-slate-950 hover:bg-emerald-300">Create your account</Link>
          <Link href="/login" className="rounded-xl border border-white/20 px-6 py-3 font-semibold text-white hover:bg-white/10">Sign in</Link>
        </div>
        <div className="mt-20 grid gap-4 border-t border-white/10 pt-8 sm:grid-cols-3">
          {[
            ["Track clearly", "Record income and expenses in one place."],
            ["Plan confidently", "Set category budgets and monitor progress."],
            ["Learn from data", "See trends, spending patterns, and savings."],
          ].map(([title, description]) => (
            <div key={title}><h2 className="font-semibold">{title}</h2><p className="mt-2 text-sm text-slate-400">{description}</p></div>
          ))}
        </div>
      </section>
    </main>
  );
}
