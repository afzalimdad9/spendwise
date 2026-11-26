
"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import type { CurrentUser } from "@/lib/server-auth";

type Category = {
  id: string; name: string; type: "income" | "expense";
  color: string; icon: string; is_archived: boolean;
};
type Transaction = {
  id: string; category_id: string; amount: string; type: "income" | "expense";
  description: string; transaction_date: string; payment_method: string | null;
};
type Budget = {
  id: string; category_id: string; category_name: string; amount: string;
  spent: string; remaining: string; utilization_percent: string; month_start: string;
};
type Dashboard = {
  month_start: string; income: string; expenses: string; balance: string;
  savings_rate: string;
  category_spending: { category_id: string; category_name: string; color: string; amount: string }[];
  monthly_trends: { month: string; income: string; expenses: string }[];
  recent_transactions: Transaction[];
};
type PageData = { items: Transaction[]; total: number; limit: number; offset: number };

const money = (value: string | number, currency = "PKR") =>
  new Intl.NumberFormat("en-PK", { style: "currency", currency, maximumFractionDigits: 0 }).format(Number(value || 0));

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers);
  if (init?.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(`/api/bff/${path}`, {
    ...init,
    headers,
    cache: "no-store",
  });
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail ?? "The request could not be completed");
  return data as T;
}

const inputClass = "mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-900 outline-none focus:border-emerald-500";
const buttonClass = "rounded-xl bg-slate-950 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700 disabled:opacity-50";
const cardClass = "rounded-2xl border border-slate-200 bg-white p-5 shadow-sm";

export function Workspace({ user }: { user: CurrentUser }) {
  const router = useRouter();
  const [section, setSection] = useState("overview");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [transactions, setTransactions] = useState<PageData | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");

  const [txType, setTxType] = useState<"income" | "expense">("expense");
  const [txCategory, setTxCategory] = useState("");
  const [txAmount, setTxAmount] = useState("");
  const [txDescription, setTxDescription] = useState("");
  const [txDate, setTxDate] = useState(new Date().toISOString().slice(0, 10));
  const [txPayment, setTxPayment] = useState("bank_transfer");

  const [categoryName, setCategoryName] = useState("");
  const [categoryType, setCategoryType] = useState<"income" | "expense">("expense");
  const [categoryColor, setCategoryColor] = useState("#16a34a");

  const [budgetCategory, setBudgetCategory] = useState("");
  const [budgetAmount, setBudgetAmount] = useState("");
  const [budgetMonth, setBudgetMonth] = useState(new Date().toISOString().slice(0, 7) + "-01");

  const activeCategories = useMemo(() => categories.filter((item) => !item.is_archived), [categories]);
  const availableTransactionCategories = activeCategories.filter((item) => item.type === txType);
  const expenseCategories = activeCategories.filter((item) => item.type === "expense");

  const refresh = useCallback(async () => {
    setError("");
    try {
      const monthStart = new Date().toISOString().slice(0, 7) + "-01";
      const [dash, tx, cats, bgt] = await Promise.all([
        api<Dashboard>(`analytics/dashboard?month_start=${monthStart}`),
        api<PageData>("transactions?limit=50&offset=0"),
        api<Category[]>("categories?include_archived=true"),
        api<Budget[]>("budgets"),
      ]);
      setDashboard(dash);
      setTransactions(tx);
      setCategories(cats);
      setBudgets(bgt);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load SpendWise data");
    }
  }, []);

  // eslint-disable-next-line
  useEffect(() => { void refresh(); }, [refresh]);

  async function submitTransaction(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true); setError(""); setNotice("");
    try {
      await api("transactions", {
        method: "POST",
        body: JSON.stringify({
          category_id: txCategory, amount: txAmount, type: txType,
          description: txDescription, transaction_date: txDate,
          payment_method: txPayment || null,
        }),
      });
      setTxAmount(""); setTxDescription("");
      setNotice("Transaction saved.");
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to save transaction");
    } finally { setBusy(false); }
  }

  async function submitCategory(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true); setError(""); setNotice("");
    try {
      await api("categories", {
        method: "POST",
        body: JSON.stringify({ name: categoryName, type: categoryType, color: categoryColor, icon: "wallet" }),
      });
      setCategoryName(""); setNotice("Category created."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to create category");
    } finally { setBusy(false); }
  }

  async function archiveCategory(id: string) {
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`categories/${id}`, { method: "DELETE" });
      setNotice("Category archived."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to archive category");
    } finally { setBusy(false); }
  }

  async function submitBudget(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true); setError(""); setNotice("");
    try {
      await api("budgets", {
        method: "POST",
        body: JSON.stringify({ category_id: budgetCategory, amount: budgetAmount, month_start: budgetMonth }),
      });
      setBudgetAmount(""); setNotice("Budget created."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to create budget");
    } finally { setBusy(false); }
  }

  async function editTransaction(id: string, currentDescription: string) {
    const description = window.prompt("Update transaction description", currentDescription);
    if (description === null || !description.trim()) return;
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`transactions/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ description: description.trim() }),
      });
      setNotice("Transaction updated."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update transaction");
    } finally { setBusy(false); }
  }

  async function editCategory(id: string, currentName: string) {
    const name = window.prompt("Update category name", currentName);
    if (name === null || !name.trim()) return;
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`categories/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ name: name.trim() }),
      });
      setNotice("Category updated."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update category");
    } finally { setBusy(false); }
  }

  async function editBudget(id: string, currentAmount: string) {
    const amount = window.prompt("Update monthly budget amount", currentAmount);
    if (amount === null || !amount.trim() || Number(amount) <= 0) return;
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`budgets/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ amount }),
      });
      setNotice("Budget updated."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update budget");
    } finally { setBusy(false); }
  }

  async function deleteTransaction(id: string) {
    if (!window.confirm("Delete this transaction?")) return;
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`transactions/${id}`, { method: "DELETE" });
      setNotice("Transaction deleted."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to delete transaction");
    } finally { setBusy(false); }
  }

  async function deleteBudget(id: string) {
    if (!window.confirm("Delete this budget?")) return;
    setBusy(true); setError(""); setNotice("");
    try {
      await api(`budgets/${id}`, { method: "DELETE" });
      setNotice("Budget deleted."); await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to delete budget");
    } finally { setBusy(false); }
  }

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    router.replace("/login");
    router.refresh();
  }

  const navigation = [
    ["overview", "Overview"], ["transactions", "Transactions"],
    ["categories", "Categories"], ["budgets", "Budgets"],
  ];

  return (
    <main className="min-h-screen bg-slate-50 text-slate-950">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <div>
            <p className="text-lg font-black tracking-tight">spend<span className="text-emerald-600">wise</span></p>
            <p className="text-xs text-slate-500">Personal finance workspace</p>
          </div>
          <div className="flex items-center gap-4">
            <span className="hidden text-sm text-slate-600 sm:inline">{user.email}</span>
            <button onClick={logout} className="rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium hover:bg-slate-50">Sign out</button>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-7xl px-5 py-8">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-emerald-700">YOUR FINANCES, IN FOCUS</p>
            <h1 className="mt-1 text-3xl font-bold tracking-tight">Good to see you</h1>
            <p className="mt-1 text-sm text-slate-500">A clear view of your money starts here.</p>
          </div>
          <a href="/api/bff/analytics/export.csv" className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold hover:bg-slate-100">
            Export transactions CSV
          </a>
        </div>

        <nav className="mb-7 flex flex-wrap gap-2">
          {navigation.map(([key, label]) => (
            <button key={key} onClick={() => setSection(key)}
              className={`rounded-xl px-4 py-2.5 text-sm font-semibold ${section === key ? "bg-slate-950 text-white" : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-100"}`}>
              {label}
            </button>
          ))}
        </nav>

        {error && <p role="alert" className="mb-5 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">{error}</p>}
        {notice && <p role="status" className="mb-5 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">{notice}</p>}

        {section === "overview" && (
          <section className="space-y-6">
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {[
                ["Income", dashboard?.income ?? "0", "text-emerald-700"],
                ["Expenses", dashboard?.expenses ?? "0", "text-rose-700"],
                ["Net balance", dashboard?.balance ?? "0", "text-slate-950"],
                ["Savings rate", `${dashboard?.savings_rate ?? "0"}%`, "text-blue-700"],
              ].map(([label, value, color]) => (
                <article key={label} className={cardClass}>
                  <p className="text-sm text-slate-500">{label}</p>
                  <p className={`mt-3 text-2xl font-bold ${color}`}>{label === "Savings rate" ? value : money(value, user.currency_code)}</p>
                  <p className="mt-2 text-xs text-slate-400">Current calendar month</p>
                </article>
              ))}
            </div>
            <div className="grid gap-5 lg:grid-cols-2">
              <article className={cardClass}>
                <h2 className="font-semibold">Monthly trend</h2>
                <p className="mt-1 text-sm text-slate-500">Income and expenses across the last six months.</p>
                <div className="mt-6 space-y-4">
                  {(dashboard?.monthly_trends ?? []).map((item) => {
                    const max = Math.max(...(dashboard?.monthly_trends ?? []).flatMap((x) => [Number(x.income), Number(x.expenses)]), 1);
                    return <div key={item.month}>
                      <div className="mb-1 flex justify-between text-xs text-slate-500"><span>{item.month}</span><span>{money(item.income, user.currency_code)} / {money(item.expenses, user.currency_code)}</span></div>
                      <div className="flex h-2 gap-1 overflow-hidden rounded-full bg-slate-100">
                        <div className="rounded-full bg-emerald-500" style={{ width: `${Number(item.income) / max * 100}%` }} />
                        <div className="rounded-full bg-rose-400" style={{ width: `${Number(item.expenses) / max * 100}%` }} />
                      </div>
                    </div>;
                  })}
                </div>
                <div className="mt-5 flex gap-4 text-xs text-slate-500"><span>● Income</span><span className="text-rose-500">● Expenses</span></div>
              </article>
              <article className={cardClass}>
                <h2 className="font-semibold">Spending by category</h2>
                <p className="mt-1 text-sm text-slate-500">Where this month&apos;s expenses went.</p>
                <div className="mt-5 space-y-4">
                  {(dashboard?.category_spending ?? []).length === 0 && <p className="text-sm text-slate-400">No expenses recorded this month.</p>}
                  {(dashboard?.category_spending ?? []).map((item) => {
                    const total = Number(dashboard?.expenses ?? 0) || 1;
                    return <div key={item.category_id}>
                      <div className="mb-1 flex justify-between text-sm"><span>{item.category_name}</span><span className="font-medium">{money(item.amount, user.currency_code)}</span></div>
                      <div className="h-2 rounded-full bg-slate-100"><div className="h-2 rounded-full" style={{ width: `${Number(item.amount) / total * 100}%`, backgroundColor: item.color }} /></div>
                    </div>;
                  })}
                </div>
              </article>
            </div>
            <article className={cardClass}>
              <div className="flex items-center justify-between"><h2 className="font-semibold">Recent transactions</h2><button onClick={() => setSection("transactions")} className="text-sm font-semibold text-emerald-700">View all</button></div>
              <TransactionTable items={dashboard?.recent_transactions ?? []} categories={categories} currency={user.currency_code} onDelete={deleteTransaction} onEdit={editTransaction} />
            </article>
          </section>
        )}

        {section === "transactions" && (
          <section className="grid gap-5 xl:grid-cols-[360px_1fr]">
            <article className={cardClass}>
              <h2 className="font-semibold">Add transaction</h2>
              <form onSubmit={submitTransaction} className="mt-4 space-y-3">
                <label className="block text-sm">Type<select className={inputClass} value={txType} onChange={(e) => setTxType(e.target.value as "income" | "expense")}><option value="expense">Expense</option><option value="income">Income</option></select></label>
                <label className="block text-sm">Category<select required className={inputClass} value={txCategory} onChange={(e) => setTxCategory(e.target.value)}>{availableTransactionCategories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
                <label className="block text-sm">Amount<input required min="0.01" step="0.01" type="number" className={inputClass} value={txAmount} onChange={(e) => setTxAmount(e.target.value)} placeholder="0.00" /></label>
                <label className="block text-sm">Description<input required maxLength={255} className={inputClass} value={txDescription} onChange={(e) => setTxDescription(e.target.value)} placeholder="What was this for?" /></label>
                <label className="block text-sm">Date<input required type="date" className={inputClass} value={txDate} onChange={(e) => setTxDate(e.target.value)} /></label>
                <label className="block text-sm">Payment method<select className={inputClass} value={txPayment} onChange={(e) => setTxPayment(e.target.value)}><option value="bank_transfer">Bank transfer</option><option value="cash">Cash</option><option value="card">Card</option><option value="mobile_wallet">Mobile wallet</option><option value="other">Other</option></select></label>
                <button disabled={busy || !txCategory} className={`${buttonClass} w-full`}>Save transaction</button>
                {availableTransactionCategories.length === 0 && <p className="text-xs text-amber-700">Create a {txType} category first.</p>}
              </form>
            </article>
            <article className={cardClass}>
              <h2 className="font-semibold">Transaction history</h2>
              <p className="mt-1 text-sm text-slate-500">{transactions?.total ?? 0} records</p>
              <TransactionTable items={transactions?.items ?? []} categories={categories} currency={user.currency_code} onDelete={deleteTransaction} onEdit={editTransaction} />
            </article>
          </section>
        )}

        {section === "categories" && (
          <section className="grid gap-5 lg:grid-cols-[360px_1fr]">
            <article className={cardClass}>
              <h2 className="font-semibold">Create category</h2>
              <form onSubmit={submitCategory} className="mt-4 space-y-3">
                <label className="block text-sm">Name<input required maxLength={100} className={inputClass} value={categoryName} onChange={(e) => setCategoryName(e.target.value)} placeholder="e.g. Groceries" /></label>
                <label className="block text-sm">Type<select className={inputClass} value={categoryType} onChange={(e) => setCategoryType(e.target.value as "income" | "expense")}><option value="expense">Expense</option><option value="income">Income</option></select></label>
                <label className="block text-sm">Color<input type="color" className={`${inputClass} h-11`} value={categoryColor} onChange={(e) => setCategoryColor(e.target.value)} /></label>
                <button disabled={busy} className={`${buttonClass} w-full`}>Create category</button>
              </form>
            </article>
            <article className={cardClass}>
              <h2 className="font-semibold">Your categories</h2>
              <div className="mt-4 space-y-2">
                {categories.map((category) => <div key={category.id} className="flex items-center justify-between rounded-xl border border-slate-100 p-3">
                  <div className="flex items-center gap-3"><span className="h-3 w-3 rounded-full" style={{ backgroundColor: category.color }} /><div><p className="text-sm font-medium">{category.name}</p><p className="text-xs capitalize text-slate-500">{category.type}{category.is_archived ? " · archived" : ""}</p></div></div>
                  {!category.is_archived && <div className="flex gap-3"><button onClick={() => void editCategory(category.id, category.name)} className="text-xs font-semibold text-emerald-700">Edit</button><button onClick={() => void archiveCategory(category.id)} className="text-xs font-semibold text-rose-600">Archive</button></div>}
                </div>)}
                {categories.length === 0 && <p className="text-sm text-slate-400">Your categories will appear here.</p>}
              </div>
            </article>
          </section>
        )}

        {section === "budgets" && (
          <section className="grid gap-5 lg:grid-cols-[360px_1fr]">
            <article className={cardClass}>
              <h2 className="font-semibold">Set monthly budget</h2>
              <form onSubmit={submitBudget} className="mt-4 space-y-3">
                <label className="block text-sm">Expense category<select required className={inputClass} value={budgetCategory} onChange={(e) => setBudgetCategory(e.target.value)}>{expenseCategories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
                <label className="block text-sm">Monthly limit<input required min="0.01" step="0.01" type="number" className={inputClass} value={budgetAmount} onChange={(e) => setBudgetAmount(e.target.value)} placeholder="0.00" /></label>
                <label className="block text-sm">Month<input required type="month" className={inputClass} value={budgetMonth.slice(0, 7)} onChange={(e) => setBudgetMonth(`${e.target.value}-01`)} /></label>
                <button disabled={busy || !budgetCategory} className={`${buttonClass} w-full`}>Create budget</button>
                {expenseCategories.length === 0 && <p className="text-xs text-amber-700">Create an expense category first.</p>}
              </form>
            </article>
            <article className={cardClass}>
              <h2 className="font-semibold">Budget performance</h2>
              <div className="mt-4 space-y-4">
                {budgets.map((budget) => {
                  const ratio = Math.min(Number(budget.utilization_percent), 100);
                  return <div key={budget.id} className="rounded-xl border border-slate-100 p-4">
                    <div className="flex items-start justify-between gap-3"><div><p className="font-medium">{budget.category_name}</p><p className="text-xs text-slate-500">{budget.month_start.slice(0, 7)}</p></div><div className="flex gap-3"><button onClick={() => void editBudget(budget.id, budget.amount)} className="text-xs font-semibold text-emerald-700">Edit</button><button onClick={() => void deleteBudget(budget.id)} className="text-xs font-semibold text-rose-600">Delete</button></div></div>
                    <div className="mt-3 flex justify-between text-sm"><span>{money(budget.spent, user.currency_code)} spent</span><span>{money(budget.amount, user.currency_code)} limit</span></div>
                    <div className="mt-2 h-2 rounded-full bg-slate-100"><div className={`h-2 rounded-full ${Number(budget.utilization_percent) > 100 ? "bg-rose-500" : "bg-emerald-500"}`} style={{ width: `${ratio}%` }} /></div>
                    <p className="mt-2 text-xs text-slate-500">{Number(budget.utilization_percent).toFixed(1)}% used · {money(budget.remaining, user.currency_code)} remaining</p>
                  </div>;
                })}
                {budgets.length === 0 && <p className="text-sm text-slate-400">No budgets yet. Create one to track category spending.</p>}
              </div>
            </article>
          </section>
        )}
      </div>
    </main>
  );
}

function TransactionTable({
  items, categories, currency, onDelete, onEdit,
}: {
  items: Transaction[]; categories: Category[]; currency: string;
  onDelete: (id: string) => void;
  onEdit: (id: string, description: string) => void;
}) {
  const categoryById = new Map(categories.map((category) => [category.id, category.name]));
  if (!items.length) return <p className="py-8 text-center text-sm text-slate-400">No transactions to display yet.</p>;

  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full min-w-[600px] text-left text-sm">
        <thead className="text-xs uppercase tracking-wide text-slate-400"><tr><th className="py-3">Description</th><th>Date</th><th>Category</th><th>Amount</th><th /></tr></thead>
        <tbody className="divide-y divide-slate-100">
          {items.map((item) => <tr key={item.id}>
            <td className="py-3 pr-3"><p className="font-medium">{item.description}</p><p className="text-xs capitalize text-slate-400">{item.type}</p></td>
            <td className="text-slate-500">{item.transaction_date}</td>
            <td className="text-slate-500">{categoryById.get(item.category_id) ?? "Category"}</td>
            <td className={`font-semibold ${item.type === "income" ? "text-emerald-700" : "text-slate-900"}`}>{item.type === "income" ? "+" : "−"}{money(item.amount, currency)}</td>
            <td className="text-right"><div className="flex justify-end gap-3"><button onClick={() => onEdit(item.id, item.description)} className="text-xs text-emerald-700 hover:underline">Edit</button><button onClick={() => onDelete(item.id)} className="text-xs text-rose-600 hover:underline">Delete</button></div></td>
          </tr>)}
        </tbody>
      </table>
    </div>
  );
}
