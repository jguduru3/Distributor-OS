import { chromium, devices } from "playwright";
import * as D from "/home/claude/demo-pdf/data.mjs";
const OUT = "/home/claude/ui/"; const BASE = "http://localhost:4173";
const R = { "GET /api/me": D.me, "GET /api/signup": { enabled: true }, "GET /api/dashboard": D.dashboard, "GET /api/inbox": D.inbox,
  "GET /api/inbox/1": D.threads[1], "GET /api/inbox/1/draft": D.drafts[1], "GET /api/godowns": D.godowns, "GET /api/inventory": D.inventory,
  "GET /api/inventory/expiring": [], "GET /api/orders": D.orders, "GET /api/orders/summary": D.summary, "GET /api/orders/vehicles": D.vehicles,
  "GET /api/customers": D.customers, "GET /api/customers/tiers": D.tiers, "GET /api/collections": D.aging, "GET /api/payments/today": D.receipts,
  "GET /api/field": D.field, "GET /api/field/visits/today": D.visits, "GET /api/field/live": D.live, "GET /api/tally": D.tally, "GET /api/users": D.users,
  "GET /api/purchases": D.purchases, "GET /api/purchases/suggestions": D.suggestions, "GET /api/suppliers": D.suppliers, "GET /api/field/salespeople": [] };
const b = await chromium.launch();
async function shot(name, path, o = {}) {
  const ctx = await b.newContext({ viewport: o.vp ?? { width: 1440, height: 900 }, deviceScaleFactor: o.dsf ?? 1, ...(o.dev ?? {}), colorScheme: o.dark ? "dark" : "light" });
  if (!o.out) await ctx.addInitScript(() => sessionStorage.setItem("dos.token", "demo"));
  await ctx.route("**/api/**", r => { const u = new URL(r.request().url()); const h = R[`${r.request().method()} ${u.pathname}`];
    return r.fulfill({ status: h !== undefined ? 200 : 404, contentType: "application/json", body: JSON.stringify(h ?? { message: "no mock" }) }); });
  const p = await ctx.newPage(); const errs = []; p.on("pageerror", e => errs.push(e.message)); p.on("console", m => m.type() === "error" && errs.push(m.text()));
  await p.goto(BASE + path); await p.waitForTimeout(900);
  if (o.act) { await o.act(p); await p.waitForTimeout(500); }
  await p.screenshot({ path: OUT + name + ".png", fullPage: !!o.full });
  if (errs.length) console.log(name, errs.slice(0, 3)); await ctx.close();
}
const which = process.argv.slice(2);
const all = {
  login: () => shot("login", "/", { out: true }),
  dash: () => shot("dash", "/"),
  inbox: () => shot("inbox", "/inbox", { act: p => p.locator(".chat-i").first().click() }),
  orders: () => shot("orders", "/orders", { full: true }),
  inv: () => shot("inv", "/inventory"),
  cust: () => shot("cust", "/customers"),
  coll: () => shot("coll", "/collections"),
  dark: () => shot("dark", "/", { dark: true }),
  phone: () => shot("phone", "/", { dev: devices["iPhone 13"], full: false }),
  modal: () => shot("modal", "/orders", { act: async p => { const bt = p.getByRole("button", { name: /new order/i }); if (await bt.count()) await bt.first().click(); } }),
};
for (const k of (which.length ? which : Object.keys(all))) await all[k]();
await b.close();
