import { chromium, devices } from "playwright";
import * as D from "/home/claude/demo-pdf/data.mjs";
const OUT = "/home/claude/demo-pdf/shots/";
const BASE = "http://localhost:4173";
const FONT_CSS = `:root{--f-body:"Inter",system-ui,sans-serif !important;--f-num:"Inter",system-ui,sans-serif !important}
 .num,.kpi .val,.axis text{font-feature-settings:"tnum" 1}`;

function electricals(extra = {}) {
  return { "GET /api/me": D.me, "GET /api/signup": { enabled: true }, "GET /api/dashboard": D.dashboard, "GET /api/inbox": D.inbox,
    "GET /api/inbox/1": D.threads[1], "GET /api/inbox/1/draft": D.drafts[1], "GET /api/inbox/2": D.threads[2], "GET /api/inbox/2/draft": D.drafts[2],
    "GET /api/inbox/4": D.threads[4], "GET /api/inbox/4/draft": D.drafts[4],
    "GET /api/godowns": D.godowns, "GET /api/inventory": D.inventory, "GET /api/inventory/expiring": [], "GET /api/orders": D.orders,
    "GET /api/orders/summary": D.summary, "GET /api/orders/vehicles": D.vehicles, "GET /api/customers": D.customers, "GET /api/customers/tiers": D.tiers,
    "GET /api/collections": D.aging, "GET /api/payments/today": D.receipts, "GET /api/field": D.field, "GET /api/field/visits/today": D.visits,
    "GET /api/field/live": D.live, "GET /api/tally": D.tally, "GET /api/users": D.users, "GET /api/purchases": D.purchases,
    "GET /api/purchases/suggestions": D.suggestions, "GET /api/suppliers": D.suppliers, "GET /api/purchases/9": D.poDetail,
    "GET /api/inventory/7": { id: 7, sku: "RC40", name: "RCCB 40A 4P 30mA", batchTracked: false, godowns: [{ godownId: 1, godown: "Hadapsar godown", onHand: 22, reserved: 6 }, { godownId: 2, godown: "Chakan branch", onHand: 10, reserved: 0 }], batches: [] },
    "GET /api/field/salespeople": D.users.filter(u => u.role === "SALES"), ...extra };
}
const pharmaMe = { ...D.me, name: "Sai Patwardhan", tenantName: "Sai Medico Distributors" };
const pharmaInbox = [{ id: 11, phone: "919890500002", status: "NEW", customer: "Lifeline Chemists", town: "Karve Nagar", preview: "Azithro 500 10 strips\nParacetamol 650 30", lastMessageAt: "2026-11-24T05:40:00Z" },
  { id: 12, phone: "919890500001", status: "NEW", customer: "Shree Ganesh Medical", town: "Kothrud", preview: "Namaste, please send\nDolo 650 - 40 strips", lastMessageAt: "2026-11-24T05:38:00Z" }];
function pharma(extra = {}) {
  return { "GET /api/me": pharmaMe, "GET /api/inbox": pharmaInbox,
    "GET /api/inbox/11": { ...pharmaInbox[0], customerId: 32, tier: "Retail chemist", messages: [{ id: 1, direction: "IN", kind: "TEXT", body: "Azithro 500 10 strips\nParacetamol 650 30", createdAt: "2026-11-24T05:40:00Z" }] },
    "GET /api/inbox/11/draft": { godownId: 11, lines: [
      { raw: "Azithro 500 10 strips", qty: 10, productId: 22, sku: "AZI500", name: "Azithromycin 500 mg (strip of 3)", rate: 63.9, gstRate: 12, priceSource: "Retail chemist -10%", free: 220, requiresLicence: true },
      { raw: "Paracetamol 650 30", qty: 30, productId: 20, sku: "PCM650", name: "Paracetamol 650 mg (strip of 15)", rate: 27.45, gstRate: 12, priceSource: "Retail chemist -10%", free: 2100 }],
      credit: { limit: 100000, outstanding: 26750, openOrders: 0, oldestDays: 48 }, licence: { number: "MH-PZ3-445566", expiry: "2026-11-14" } },
    "GET /api/godowns": [{ id: 11, code: "MAIN", name: "Main store", isDefault: true }, { id: 12, code: "COLD", name: "Cold room (2-8 °C)", isDefault: false }],
    "GET /api/inventory": D.pharmaInventory, "GET /api/inventory/expiring": D.pharmaExpiring, "GET /api/inventory/20": D.pcmDetail,
    "GET /api/purchases": [{ id: 19, number: 41, status: "SENT", total: 6195, supplier: "Medisupply C&F Agency", godown: "Cold room (2-8 °C)", late: false, summary: "50x INS30", expectedDate: "2026-11-26" }],
    "GET /api/purchases/suggestions": [], "GET /api/suppliers": [{ id: 9, name: "Medisupply C&F Agency", phone: "919821066600", leadDays: 2, openOrders: 1 }],
    "GET /api/purchases/19": D.pharmaPo, ...extra };
}

const browser = await chromium.launch();
async function shot(name, path, routes, opts = {}) {
  const ctx = await browser.newContext({ viewport: opts.viewport ?? { width: 1440, height: 900 }, deviceScaleFactor: 2, ...(opts.device ?? {}) });
  if (!opts.loggedOut) await ctx.addInitScript(() => sessionStorage.setItem("dos.token", "demo"));
  await ctx.route("https://fonts.googleapis.com/**", r => r.abort());
  await ctx.route("**/api/**", r => { const u = new URL(r.request().url()); const k = `${r.request().method()} ${u.pathname}`;
    const hit = routes[k] ?? routes[`${k}${u.search}`];
    return r.fulfill({ status: hit !== undefined ? 200 : 404, contentType: "application/json", body: JSON.stringify(hit ?? { message: "no mock" }) }); });
  const page = await ctx.newPage();
  const errs = []; page.on("pageerror", e => errs.push(e.message));
  await page.goto(BASE + path);
  await page.addStyleTag({ content: FONT_CSS });
  await page.waitForTimeout(500);
  if (opts.act) await opts.act(page);
  await page.waitForTimeout(350);
  await page.mouse.move(0, 0);
  const file = OUT + name + ".png";
  if (opts.selector) await page.locator(opts.selector).first().screenshot({ path: file });
  else await page.screenshot({ path: file, fullPage: !!opts.full });
  console.log(name, errs.length ? "ERR " + errs.join("; ") : "ok");
  await ctx.close();
}

const R = electricals();
await shot("login", "/", { "GET /api/signup": { enabled: true } }, { loggedOut: true, viewport: { width: 1200, height: 720 }, selector: "form.card" });
await shot("signup", "/", { "GET /api/signup": { enabled: true } }, { loggedOut: true, viewport: { width: 1200, height: 820 }, selector: "form.card", act: p => p.getByRole("button", { name: /Create an account/ }).click() });
await shot("dashboard", "/", R, { full: true });
await shot("inbox", "/inbox", R, { viewport: { width: 1440, height: 980 } });
await shot("inbox-hold", "/inbox", R, { viewport: { width: 1440, height: 900 }, act: p => p.getByRole("listitem").filter({ hasText: "Shiv Shakti" }).click() });
await shot("inbox-voice", "/inbox", R, { viewport: { width: 1440, height: 900 }, act: p => p.getByRole("listitem").filter({ hasText: "Om Sai" }).click() });
await shot("orders", "/orders", R, { viewport: { width: 1440, height: 760 } });
await shot("new-order", "/orders", R, { viewport: { width: 1440, height: 860 }, selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "New order" }).click(); await p.getByLabel("Customer").selectOption("3");
  await p.getByLabel("Item 1", { exact: true }).selectOption("1"); await p.getByLabel("Quantity 1").fill("12");
  await p.getByRole("button", { name: "Add item" }).click(); await p.getByLabel("Item 2", { exact: true }).selectOption("5"); await p.getByLabel("Quantity 2").fill("50"); } });
await shot("inventory", "/inventory", R, { viewport: { width: 1440, height: 860 } });
await shot("transfer", "/inventory", R, { selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "Transfer stock" }).click(); await p.locator("#tr-p").selectOption("7"); await p.getByLabel("Quantity").fill("6"); } });
await shot("purchases", "/purchases", R, { full: true });
await shot("grn", "/purchases", R, { selector: ".modal", act: async p => {
  await p.getByRole("row").filter({ hasText: "PO-300" }).getByRole("button", { name: "Open" }).click();
  await p.getByLabel("Quantity received for RC40").fill("40"); await p.getByLabel("Quantity received for FEX").fill("20");
  await p.getByLabel("Supplier invoice no.").fill("SS/2026/889"); } });
await shot("customers", "/customers", R, { viewport: { width: 1440, height: 760 } });
await shot("special-rates", "/customers", { ...R, "GET /api/customers/6/prices": [{ productId: 7, sku: "RC40", name: "RCCB", rate: 2450 }, { productId: 6, sku: "M63", name: "MCB 63A", rate: 660 }] },
  { selector: ".modal", act: p => p.getByRole("row").filter({ hasText: "Kumar Contractors" }).getByRole("button", { name: "Special rates" }).click() });
await shot("collections", "/collections", R, { full: true });
await shot("payment", "/collections", R, { selector: ".modal", act: async p => {
  await p.getByRole("row").filter({ hasText: "Shiv Shakti" }).getByRole("button", { name: "Record payment" }).click();
  await p.getByLabel("Amount (₹)").fill("24600"); await p.getByLabel(/Reference/).fill("UTR 4471 2290 1183"); } });
await shot("field", "/field", R, { full: true });
await shot("tally", "/tally", R, { full: true });
await shot("team", "/team", R, { viewport: { width: 1440, height: 640 } });
// pharma
const PH = pharma();
await shot("pharma-licence", "/inbox", PH, { viewport: { width: 1440, height: 820 } });
await shot("pharma-inventory", "/inventory", PH, { full: true });
await shot("pharma-batches", "/inventory", PH, { selector: ".modal", act: p => p.getByRole("row").filter({ hasText: "PCM650" }).getByRole("button", { name: "Stock detail" }).click() });
await shot("pharma-grn", "/purchases", PH, { selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "Open" }).click(); await p.getByLabel("Quantity received for INS30").fill("50");
  await p.getByLabel("Batch number for INS30").fill("IN27A01"); await p.getByLabel("Expiry for INS30").fill("2027-11-30"); } });
// phone
const phone = { device: devices["Pixel 7"], viewport: undefined };
const salesMe = { ...D.me, name: "Amit Jadhav", role: "SALES" };
await shot("phone-inbox", "/inbox", R, { ...phone, device: { ...devices["Pixel 7"] }, viewport: { width: 412, height: 915 } });
await shot("phone-field", "/field", { ...R, "GET /api/me": salesMe, "GET /api/field/visits/today": D.visits.slice(1, 2) }, { device: { ...devices["Pixel 7"] }, viewport: { width: 412, height: 915 } });
await shot("phone-dashboard", "/", R, { device: { ...devices["Pixel 7"] }, viewport: { width: 412, height: 915 } });
await browser.close();
