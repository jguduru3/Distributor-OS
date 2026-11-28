import { useState, type FormEvent } from "react";
import { api, post, put } from "../../shared/api/client";
import { can, useUser } from "../../shared/auth/session";
import { Kpi, Loading, Modal, PageTop, Pill, useAction, useApi } from "../../shared/ui/ui";
import { inr, time } from "../../shared/lib/format";

interface V { id: number; type: string; ref: string; party: string; amount: number; attempts?: number; lastError?: string; voucherNo?: string; postedAt?: string }
interface Status { mode: string; company?: string; autoSync: boolean; connected: boolean; lastPullAt?: string; lastPullSummary?: string; mapping: Record<string, string>; queue: V[]; failed: V[]; log: V[]; postedToday: number }

const FIELDS = [
  ["company", "Tally company name"], ["salesLedger", "Sales ledger"], ["cgstLedger", "Output CGST ledger"],
  ["sgstLedger", "Output SGST ledger"], ["bankLedger", "Receipts go to (bank or cash ledger)"],
  ["purchaseLedger", "Purchase ledger"], ["inputCgstLedger", "Input CGST ledger"], ["inputSgstLedger", "Input SGST ledger"],
  ["debtorsGroup", "Customer group in Tally"],
] as const;
type Key = "url" | (typeof FIELDS)[number][0];
interface SettingsResp { settings: Partial<Record<Key, string | null>>; defaults: Partial<Record<Key, string>>; sharedConnection: boolean }

const typeLabel = (t: string) => (t === "SALES" ? "Sales" : t === "PURCHASE" ? "Purchase" : "Receipt");

export default function Tally() {
  const user = useUser();
  const s = useApi(sig => api<Status>("/api/tally", { signal: sig }));
  const { busy, run } = useAction();
  const [applyStock, setApplyStock] = useState(false);
  const [editing, setEditing] = useState(false);
  if (!s.data) return <Loading error={s.error} onRetry={s.reload} />;
  const d = s.data;
  const sync = () => run(() => post<{ posted: number; failed: number }>("/api/tally/sync"),
    r => `${r.posted} voucher${r.posted === 1 ? "" : "s"} posted to Tally${r.failed ? `, ${r.failed} failed` : ""}`).then(s.reload).catch(() => {});
  return (
    <>
      <PageTop title="Tally sync" sub={`${d.mode === "http" ? "Connected to TallyPrime" : "Mock mode (no Tally connected)"}${d.company ? ` · ${d.company}` : ""}${d.autoSync ? " · auto-sync every minute" : ""}`}>
        <button className="btn pri" disabled={busy || d.queue.length === 0} onClick={sync}>{busy ? "Posting…" : `Push ${d.queue.length} voucher${d.queue.length === 1 ? "" : "s"} to Tally`}</button>
      </PageTop>
      <div className="grid g-kpi" style={{ gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))" }}>
        <Kpi label="Waiting to post" value={d.queue.length} detail={d.queue.length ? <Pill tone="warn">Queued</Pill> : <Pill tone="good">Up to date</Pill>} />
        <Kpi label="Posted today" value={d.postedToday} detail="Sales, receipt and purchase vouchers" />
        <Kpi label="Failed" value={d.failed.length} detail={d.failed.length ? <Pill tone="bad">Needs attention</Pill> : <Pill tone="good">None</Pill>} />
      </div>
      {d.failed.length > 0 && <div className="card"><div className="card-h"><h2>Failed vouchers</h2></div><div className="tbl-wrap"><table>
        <thead><tr><th>Ref</th><th>Party</th><th className="r">Amount</th><th>Error</th><th /></tr></thead>
        <tbody>{d.failed.map(v => <tr key={v.id}><td className="num">{v.ref}</td><td>{v.party}</td><td className="r num">{inr(v.amount)}</td><td className="sub">{v.lastError}</td>
          <td><button className="btn sm" disabled={busy} onClick={() => run(() => post(`/api/tally/failed/${v.id}/retry`), "Queued again").then(s.reload).catch(() => {})}>Retry</button></td></tr>)}</tbody>
      </table></div></div>}
      <div className="grid g-2e">
        <div className="card"><div className="card-h"><h2>Queue</h2></div>{d.queue.length === 0 ? <div className="empty">Nothing waiting.</div> : <div className="tbl-wrap"><table>
          <thead><tr><th>Type</th><th>Ref</th><th>Party ledger</th><th className="r">Amount</th></tr></thead>
          <tbody>{d.queue.map(v => <tr key={v.id}><td>{typeLabel(v.type)}</td><td className="num">{v.ref}{v.lastError && <span className="sub" style={{ color: "var(--warn)" }}>Retrying: {v.lastError}</span>}</td><td>{v.party}</td><td className="r num">{inr(v.amount)}</td></tr>)}</tbody>
        </table></div>}</div>
        <div className="card"><div className="card-h"><h2>Recently posted</h2></div>{d.log.length === 0 ? <div className="empty">Nothing posted yet.</div> : <div className="tbl-wrap"><table>
          <thead><tr><th>Time</th><th>Ref</th><th>Tally voucher</th></tr></thead>
          <tbody>{d.log.map(v => <tr key={v.id}><td className="num">{time(v.postedAt)}</td><td className="num">{v.ref}<span className="sub">{v.party}</span></td><td className="num">{v.voucherNo} <Pill tone="good">Posted</Pill></td></tr>)}</tbody>
        </table></div>}</div>
      </div>
      <div className="card"><div className="card-h"><h2>Pull from Tally</h2><span className="hint">{d.lastPullAt ? `Last pulled ${new Date(d.lastPullAt).toLocaleString("en-IN")}` : "Never pulled"}</span></div>
        <p style={{ margin: "0 0 10px", color: "var(--ink-2)", fontSize: 13 }}>Brings in stock items and Sundry Debtors ledgers. New customers start with a zero credit limit, so their orders wait for approval until you set one.</p>
        {d.lastPullSummary && <p className="sub" style={{ margin: "0 0 10px" }}>{d.lastPullSummary}</p>}
        <div className="row-actions">
          <label style={{ display: "flex", gap: 8, fontSize: 13 }}><input type="checkbox" checked={applyStock} onChange={e => setApplyStock(e.target.checked)} /> Also set stock to Tally's closing balance (main godown)</label>
          <button className="btn" disabled={busy} onClick={() => run(() => post<{ summary: string }>("/api/tally/pull", { applyStock }), r => `Pulled: ${r.summary}`).then(s.reload).catch(() => {})}>Pull items and customers</button>
        </div>
      </div>
      <div className="card"><div className="card-h"><h2>Tally connection</h2>
        {can(user, "OWNER") && <button className="btn sm" onClick={() => setEditing(true)}>Edit connection</button>}</div>
        {d.mode === "http" && !d.connected && <p role="alert" style={{ margin: "0 0 10px", color: "var(--bad)", fontSize: 13 }}>
          Tally is not connected for this business. Vouchers wait in the queue until an owner adds your Tally address.</p>}
        <dl className="kv"><dt>Status</dt><dd>{d.mode !== "http" ? "Mock mode (nothing is sent)" : d.connected ? <Pill tone="good">Connected</Pill> : <Pill tone="bad">Not connected</Pill>}</dd>
          <dt>Company</dt><dd>{d.company || "Not set"}</dd>
          <dt>Sales ledger</dt><dd>{d.mapping.salesLedger}</dd><dt>Tax ledgers</dt><dd>{d.mapping.cgstLedger}, {d.mapping.sgstLedger}</dd><dt>Receipts to</dt><dd>{d.mapping.bankLedger}</dd></dl></div>
      {editing && <ConnectionModal onClose={() => setEditing(false)} onDone={() => { setEditing(false); s.reload(); }} />}
    </>
  );
}

function ConnectionModal({ onClose, onDone }: { onClose: () => void; onDone: () => void }) {
  const r = useApi(sig => api<SettingsResp>("/api/tally/settings", { signal: sig }));
  const { busy, run } = useAction();
  const [f, setF] = useState<Partial<Record<Key, string>> | null>(null);
  const form = f ?? (r.data ? Object.fromEntries(Object.entries(r.data.settings).map(([k, v]) => [k, v ?? ""])) as Partial<Record<Key, string>> : null);
  const set = (k: Key) => (e: { target: { value: string } }) => setF({ ...(form ?? {}), [k]: e.target.value });
  const submit = (e: FormEvent) => {
    e.preventDefault();
    run(() => put<{ connected: boolean }>("/api/tally/settings", form), x => (x.connected ? "Tally connection saved" : "Saved. Tally is not connected yet")).then(onDone).catch(() => {});
  };
  return (
    <Modal title="Tally connection" onClose={onClose}>
      {!r.data || !form ? <Loading error={r.error} onRetry={r.reload} /> : (
        <form onSubmit={submit} style={{ display: "grid", gap: 12 }}>
          <p style={{ margin: 0, color: "var(--ink-2)", fontSize: 13 }}>TallyPrime must be reachable from the internet through a secure relay, or over your VPN. Leave a ledger blank to use the default shown. Changes apply to new vouchers.</p>
          <label className="field" htmlFor="t-url">Tally address<input id="t-url" type="url" inputMode="url" placeholder={r.data.sharedConnection ? "Using the shared connection" : "https://tally.yourcompany.in:9000"} value={form.url ?? ""} onChange={set("url")} /></label>
          {FIELDS.map(([k, label]) => (
            <label key={k} className="field" htmlFor={`t-${k}`}>{label}<input id={`t-${k}`} maxLength={200} placeholder={r.data!.defaults[k] ?? ""} value={form[k] ?? ""} onChange={set(k)} /></label>
          ))}
          <div className="actions" style={{ margin: 0 }}><button className="btn pri" disabled={busy}>Save</button><button type="button" className="btn" onClick={onClose}>Cancel</button></div>
        </form>
      )}
    </Modal>
  );
}
