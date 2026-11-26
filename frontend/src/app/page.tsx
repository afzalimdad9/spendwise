
/**
 * SpendWise landing page.
 *
 * Introduces the product and communicates
 * its primary financial management capabilities.
 */

export default function Home() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-950 px-6 text-white">
      <section className="max-w-2xl text-center">
        <p className="mb-4 text-sm font-semibold tracking-widest text-emerald-400">
          PERSONAL FINANCE INTELLIGENCE
        </p>

        <h1 className="text-5xl font-bold tracking-tight sm:text-6xl">
          Understand your money.
          <span className="block text-emerald-400">
            Control your spending.
          </span>
        </h1>

        <p className="mx-auto mt-6 max-w-xl text-lg leading-8 text-slate-400">
          Track your income, manage expenses, set budgets,
          and understand your financial habits with SpendWise.
        </p>

        <div className="mt-10 flex justify-center gap-4">
          <div className="rounded-lg bg-emerald-500 px-6 py-3 font-semibold text-slate-950">
            Coming Soon
          </div>
        </div>
      </section>
    </main>
  );
}
