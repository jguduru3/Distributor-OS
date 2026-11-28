import { FormEvent, ReactNode, useEffect, useState } from "react";
import { api, ApiError, setToken, User } from "../../shared/api/client";
import { Icon } from "../../shared/ui/icons";
import baBlue from "../../shared/assets/ba-logo-blue.png";

function Shell({ children }: { children: ReactNode }) {
  return (
    <div className="login">
      <section className="hero" aria-label="About DistributorOS">
        <img src={baBlue} alt="Better Analytics" />
        <div className="eb">DistributorOS</div>
        <h1>Run distribution with <em>control.</em></h1>
        <p>Orders, stock, credit and collections in one place, in step with Tally.</p>
        <ul>
          {["WhatsApp orders become sales orders", "Credit checked before every dispatch", "Live stock across every godown", "Invoices and receipts sync to Tally"].map(t =>
            <li key={t}><i><Icon name="check" /></i>{t}</li>)}
        </ul>
      </section>
      {children}
    </div>
  );
}

export default function Login({ onLogin }: { onLogin: (u: User) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [signupOpen, setSignupOpen] = useState(false);
  const [mode, setMode] = useState<"login" | "signup">("login");
  useEffect(() => { api<{ enabled: boolean }>("/api/signup").then(r => setSignupOpen(r.enabled)).catch(() => {}); }, []);

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy) return;
    setBusy(true); setErr("");
    try {
      const r = await api<{ token: string; user: User }>("/api/auth/login", { method: "POST", body: { email: email.trim(), password } });
      setToken(r.token);
      onLogin(r.user);
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : "Sign-in failed");
    } finally {
      setBusy(false);
    }
  }

  if (mode === "signup") return <Signup onLogin={onLogin} onBack={() => setMode("login")} />;
  return (
    <Shell>
      <form className="card" onSubmit={submit} aria-label="Sign in">
        <div><h2>Sign in</h2></div>
        <p className="lead">Welcome back. Sign in to your business.</p>
        <label htmlFor="email">Email<input id="email" type="email" autoComplete="username" required value={email} onChange={e => setEmail(e.target.value)} /></label>
        <label htmlFor="password">Password<input id="password" type="password" autoComplete="current-password" required value={password} onChange={e => setPassword(e.target.value)} /></label>
        {err && <div className="err" role="alert">{err}</div>}
        <button className="btn pri" type="submit" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
        {signupOpen && <button type="button" className="btn ghost" onClick={() => setMode("signup")}>New business? Create an account</button>}
        <div className="legal">A Better Analytics product</div>
      </form>
    </Shell>
  );
}

function Signup({ onLogin, onBack }: { onLogin: (u: User) => void; onBack: () => void }) {
  const [f, setF] = useState({ businessName: "", gstin: "", ownerName: "", email: "", password: "" });
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k: keyof typeof f) => (e: { target: { value: string } }) => setF({ ...f, [k]: e.target.value });
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy) return;
    setBusy(true); setErr("");
    try {
      const r = await api<{ token: string; user: User }>("/api/signup", { method: "POST", body: { ...f, gstin: f.gstin.trim().toUpperCase(), email: f.email.trim() } });
      setToken(r.token);
      onLogin(r.user);
    } catch (e2) {
      setErr(e2 instanceof ApiError ? e2.message : "Could not create the account");
    } finally {
      setBusy(false);
    }
  }
  return (
    <Shell>
      <form className="card" onSubmit={submit} aria-label="Create account">
        <div><h2>Create your account</h2></div>
        <p className="lead">Set up your business in a minute.</p>
        <label htmlFor="su-b">Business name<input id="su-b" required maxLength={200} value={f.businessName} onChange={set("businessName")} /></label>
        <label htmlFor="su-g">GSTIN (optional)<input id="su-g" maxLength={15} value={f.gstin} onChange={set("gstin")} /></label>
        <label htmlFor="su-n">Your name<input id="su-n" required maxLength={100} value={f.ownerName} onChange={set("ownerName")} /></label>
        <label htmlFor="su-e">Email<input id="su-e" type="email" required autoComplete="username" value={f.email} onChange={set("email")} /></label>
        <label htmlFor="su-p">Password (8+ characters)<input id="su-p" type="password" minLength={8} required autoComplete="new-password" value={f.password} onChange={set("password")} /></label>
        {err && <div className="err" role="alert">{err}</div>}
        <button className="btn pri" type="submit" disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
        <button type="button" className="btn ghost" onClick={onBack}>I already have an account</button>
      </form>
    </Shell>
  );
}
