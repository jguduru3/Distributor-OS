import { useEffect, useRef, useState } from "react";
import { NavLink, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { api, getToken, Role, setToken, User } from "../shared/api/client";
import Login from "../features/auth/Login";
import Dashboard from "../features/dashboard/Dashboard";
import Inbox from "../features/inbox/Inbox";
import Orders from "../features/orders/Orders";
import Inventory from "../features/inventory/Inventory";
import Customers from "../features/customers/Customers";
import Collections from "../features/collections/Collections";
import Field from "../features/field/Field";
import Tally from "../features/tally/Tally";
import Team from "../features/team/Team";
import Purchases from "../features/purchases/Purchases";
import { UserCtx } from "../shared/auth/session";
import { Icon, IconName } from "../shared/ui/icons";
import { Theme, useTheme } from "./theme";
import { useTableLabels } from "./useTableLabels";
import baBlue from "../shared/assets/ba-logo-blue.png";
import baWhite from "../shared/assets/ba-logo-white.png";


type NavItem = { path: string; label: string; short: string; icon: IconName; group: "Operate" | "Money" | "Admin"; roles: Role[]; el: JSX.Element };
const ALL: Role[] = ["OWNER", "ACCOUNTANT", "SALES", "DELIVERY"];
const NAV: NavItem[] = [
  { path: "/", icon: "home", label: "Dashboard", short: "Home", group: "Operate", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Dashboard /> },
  { path: "/inbox", icon: "chat", label: "WhatsApp orders", short: "WhatsApp", group: "Operate", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Inbox /> },
  { path: "/orders", icon: "orders", label: "Sales orders", short: "Orders", group: "Operate", roles: ALL, el: <Orders /> },
  { path: "/inventory", icon: "box", label: "Inventory", short: "Stock", group: "Operate", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Inventory /> },
  { path: "/purchases", icon: "cart", label: "Purchases", short: "Purchases", group: "Operate", roles: ["OWNER", "ACCOUNTANT"], el: <Purchases /> },
  { path: "/field", icon: "pin", label: "Field & delivery", short: "Field", group: "Operate", roles: ALL, el: <Field /> },
  { path: "/customers", icon: "people", label: "Customers & credit", short: "Customers", group: "Money", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Customers /> },
  { path: "/collections", icon: "rupee", label: "Collections", short: "Collect", group: "Money", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Collections /> },
  { path: "/tally", icon: "sync", label: "Tally sync", short: "Tally", group: "Admin", roles: ["OWNER", "ACCOUNTANT"], el: <Tally /> },
  { path: "/team", icon: "team", label: "Team", short: "Team", group: "Admin", roles: ["OWNER"], el: <Team /> },
];
const GROUPS = ["Operate", "Money", "Admin"] as const;

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(!!getToken());
  const [theme, setTheme] = useTheme();

  useEffect(() => {
    const out = () => setUser(null);
    window.addEventListener("auth:logout", out);
    if (getToken()) {
      api<User>("/api/me").then(setUser).catch(() => setToken(null)).finally(() => setChecking(false));
    }
    return () => window.removeEventListener("auth:logout", out);
  }, []);

  if (checking) return <div className="skeleton">Loading…</div>;
  if (!user) return <Login onLogin={setUser} />;
  return <UserCtx.Provider value={user}><Shell user={user} theme={theme} setTheme={setTheme} onSignOut={() => { setToken(null); setUser(null); }} /></UserCtx.Provider>;
}

function Shell({ user, theme, setTheme, onSignOut }: { user: User; theme: Theme; setTheme: (t: Theme) => void; onSignOut: () => void }) {
  const items = NAV.filter(n => n.roles.includes(user.role));
  const home = items[0].path;
  const loc = useLocation();
  const current = items.find(n => (n.path === "/" ? loc.pathname === "/" : loc.pathname.startsWith(n.path))) ?? items[0];
  const [more, setMore] = useState(false);
  const mainRef = useRef<HTMLElement>(null);
  useTableLabels(mainRef);
  useEffect(() => { setMore(false); if (document.scrollingElement) document.scrollingElement.scrollTop = 0; }, [loc.pathname]);

  // phones: the four most-used modules in the tab bar, everything else under "More"
  const tabs = items.slice(0, 4);
  const link = (n: NavItem, label = n.label) => (
    <NavLink key={n.path} to={n.path} end={n.path === "/"} title={n.label} className={({ isActive }) => (isActive ? "on" : "")}>
      <Icon name={n.icon} /><span>{label}</span>
    </NavLink>
  );

  return (
    <div className="app">
      <aside className="rail" aria-label="Main navigation">
        <div className="brand"><div className="logo" aria-hidden="true">D</div><div className="brand-t"><b>DistributorOS</b><small>{user.tenantName}</small></div></div>
        <nav className="nav" aria-label="Modules">
          {GROUPS.map(g => {
            const list = items.filter(n => n.group === g);
            return list.length ? <div key={g} className="nav-group"><div className="nav-label">{g}</div>{list.map(n => link(n))}</div> : null;
          })}
        </nav>
        <div className="rail-foot">
          <div className="ba-mark"><span>A product of</span><img className="b" src={baBlue} alt="Better Analytics" /><img className="w" src={baWhite} alt="Better Analytics" /></div>
        </div>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <div className="crumbs"><span className="m-logo logo" aria-hidden="true">D</span><span className="tenant">{user.tenantName}</span><span className="sep" aria-hidden="true">/</span><b>{current.label}</b></div>
          <div className="topbar-r">
            <ThemeSwitch theme={theme} setTheme={setTheme} />
            <UserMenu user={user} onSignOut={onSignOut} />
          </div>
        </header>
        <main className="main" ref={mainRef}>
          <Routes>
            {items.map(n => <Route key={n.path} path={n.path} element={n.el} />)}
            <Route path="*" element={<Navigate to={home} replace />} />
          </Routes>
        </main>
      </div>

      <nav className="tabbar" aria-label="Quick navigation">
        {tabs.map(n => link(n, n.short))}
        {items.length > tabs.length && (
          <button type="button" className={"more-btn" + (more || !tabs.includes(current) ? " on" : "")} onClick={() => setMore(true)} aria-haspopup="dialog">
            <Icon name="grid" /><span>More</span>
          </button>
        )}
      </nav>
      {more && (
        <div className="sheet-bg" onMouseDown={e => { if (e.target === e.currentTarget) setMore(false); }}>
          <div className="sheet" role="dialog" aria-modal="true" aria-label="All modules">
            <div className="grabber" aria-hidden="true" />
            <div className="sheet-h"><b>All modules</b><button type="button" className="btn sm" onClick={() => setMore(false)}>Done</button></div>
            {/* close on any tap, including the module already open (no route change to close it) */}
            <nav className="sheet-grid" onClick={e => { if ((e.target as HTMLElement).closest("a")) setMore(false); }}>{items.map(n => link(n))}</nav>
          </div>
        </div>
      )}
    </div>
  );
}

function ThemeSwitch({ theme, setTheme }: { theme: Theme; setTheme: (t: Theme) => void }) {
  const opts: { v: Theme; icon: IconName; label: string }[] = [
    { v: "light", icon: "sun", label: "Light" }, { v: "auto", icon: "auto", label: "Match device" }, { v: "dark", icon: "moon", label: "Dark" }];
  return (
    <div className="seg" role="radiogroup" aria-label="Appearance">
      {opts.map(o => <button key={o.v} type="button" role="radio" aria-checked={theme === o.v} title={o.label} aria-label={o.label}
        className={theme === o.v ? "on" : ""} onClick={() => setTheme(o.v)}><Icon name={o.icon} /></button>)}
    </div>
  );
}

function UserMenu({ user, onSignOut }: { user: User; onSignOut: () => void }) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const close = (e: MouseEvent | KeyboardEvent) => {
      if (e instanceof KeyboardEvent ? e.key === "Escape" : !ref.current?.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", close); document.addEventListener("keydown", close);
    return () => { document.removeEventListener("mousedown", close); document.removeEventListener("keydown", close); };
  }, [open]);
  return (
    <div className="umenu" ref={ref}>
      <button type="button" className="avatar-btn" aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen(o => !o)}>
        <span className="avatar" aria-hidden="true">{initials(user.name)}</span>
        <span className="who"><b>{user.name}</b><span>{user.role.toLowerCase()}</span></span>
        <Icon name="chev" />
      </button>
      {open && (
        <div className="menu" role="menu">
          <div className="menu-h"><span className="avatar lg" aria-hidden="true">{initials(user.name)}</span><div><b>{user.name}</b><span className="role">{user.role.toLowerCase()} · {user.tenantName}</span></div></div>
          <button type="button" role="menuitem" className="menu-i" onClick={onSignOut}>Sign out</button>
        </div>
      )}
    </div>
  );
}

const initials = (name: string) => name.split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]!.toUpperCase()).join("");
