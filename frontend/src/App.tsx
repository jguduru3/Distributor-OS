import { createContext, useContext, useEffect, useState } from "react";
import { NavLink, Navigate, Route, Routes } from "react-router-dom";
import { api, getToken, Role, setToken, User } from "./api";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Inbox from "./pages/Inbox";
import Orders from "./pages/Orders";
import Inventory from "./pages/Inventory";
import Customers from "./pages/Customers";
import Collections from "./pages/Collections";
import Field from "./pages/Field";
import Tally from "./pages/Tally";
import Team from "./pages/Team";
import Purchases from "./pages/Purchases";
import { Icon, IconName } from "./components/icons";
import baBlue from "./assets/ba-logo-blue.png";
import baWhite from "./assets/ba-logo-white.png";

const UserCtx = createContext<User | null>(null);
export const useUser = () => useContext(UserCtx)!;
export const can = (u: User, ...roles: Role[]) => roles.includes(u.role);

type NavItem = { path: string; label: string; icon: IconName; roles: Role[]; el: JSX.Element };
const ALL: Role[] = ["OWNER", "ACCOUNTANT", "SALES", "DELIVERY"];
const NAV: NavItem[] = [
  { path: "/", icon: "home", label: "Dashboard", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Dashboard /> },
  { path: "/inbox", icon: "chat", label: "WhatsApp orders", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Inbox /> },
  { path: "/orders", icon: "orders", label: "Sales orders", roles: ALL, el: <Orders /> },
  { path: "/inventory", icon: "box", label: "Inventory", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Inventory /> },
  { path: "/purchases", icon: "cart", label: "Purchases", roles: ["OWNER", "ACCOUNTANT"], el: <Purchases /> },
  { path: "/customers", icon: "people", label: "Customers & credit", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Customers /> },
  { path: "/collections", icon: "rupee", label: "Collections", roles: ["OWNER", "ACCOUNTANT", "SALES"], el: <Collections /> },
  { path: "/field", icon: "pin", label: "Field & delivery", roles: ALL, el: <Field /> },
  { path: "/tally", icon: "sync", label: "Tally sync", roles: ["OWNER", "ACCOUNTANT"], el: <Tally /> },
  { path: "/team", icon: "team", label: "Team", roles: ["OWNER"], el: <Team /> },
];

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [checking, setChecking] = useState(!!getToken());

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

  const items = NAV.filter(n => n.roles.includes(user.role));
  const home = items[0].path;
  return (
    <UserCtx.Provider value={user}>
      <div className="app">
        <aside className="rail">
          <div className="brand"><div className="logo" aria-hidden="true">D</div><div><b>DistributorOS</b><small>{user.tenantName}</small></div></div>
          <div className="nav-label">Workspace</div>
          <nav className="nav" aria-label="Modules">
            {items.map(n => <NavLink key={n.path} to={n.path} end={n.path === "/"} className={({ isActive }) => (isActive ? "on" : "")}><Icon name={n.icon} /><span>{n.label}</span></NavLink>)}
          </nav>
          <div className="rail-foot">
            <div className="userbox"><div className="avatar" aria-hidden="true">{initials(user.name)}</div>
              <div className="who"><b>{user.name}</b><span>{user.role.toLowerCase()}</span></div>
              <button className="btn sm" onClick={() => { setToken(null); setUser(null); }}>Sign out</button></div>
            <div className="ba-mark"><img className="b" src={baBlue} alt="Better Analytics" /><img className="w" src={baWhite} alt="" /></div>
          </div>
        </aside>
        <main className="main">
          <Routes>
            {items.map(n => <Route key={n.path} path={n.path} element={n.el} />)}
            <Route path="*" element={<Navigate to={home} replace />} />
          </Routes>
        </main>
      </div>
    </UserCtx.Provider>
  );
}

const initials = (name: string) => name.split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]!.toUpperCase()).join("");
