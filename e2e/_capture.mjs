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
const MARKS = {};
import { writeFileSync } from "fs";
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
  if (opts.marks) {
    let ox = 0, oy = 0, W, H;
    if (opts.selector) { const b = await page.locator(opts.selector).first().boundingBox(); ox = b.x; oy = b.y; W = b.width; H = b.height; }
    else if (opts.full) { [W, H] = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.scrollHeight]); }
    else { const v = page.viewportSize(); W = v.width; H = v.height; }
    const out = [];
    for (const [n, fn, where] of opts.marks) {
      const loc = fn(page).first();
      const b = await loc.boundingBox().catch(() => null);
      if (!b) { console.log("  mark missing", name, n); continue; }
      let x = b.x - ox, y = b.y - oy;
      if (where === "right") x += b.width; else if (where === "center") { x += b.width / 2; y += b.height / 2; } else if (where === "mid-left") y += b.height / 2;
      out.push({ n, x: Math.max(1.2, Math.min(98.8, x / W * 100)), y: Math.max(1.5, Math.min(98.5, y / H * 100)) });
    }
    MARKS[name] = out;
  }
  const file = OUT + name + ".png";
  if (opts.selector) await page.locator(opts.selector).first().screenshot({ path: file });
  else await page.screenshot({ path: file, fullPage: !!opts.full });
  console.log(name, errs.length ? "ERR " + errs.join("; ") : "ok");
  await ctx.close();
}

const R = electricals();
const card = h => p => p.locator(".card").filter({ has: p.locator("h2", { hasText: h }) });
const kpi = l => p => p.locator(".kpi").filter({ has: p.locator(".lbl", { hasText: l }) });
const btn = n => p => p.getByRole("button", { name: n });
const css = c => p => p.locator(c);
const row = t => p => p.getByRole("row").filter({ hasText: t });
const txt = t => p => p.getByText(t, { exact: false });
const li = t => p => p.getByRole("listitem").filter({ hasText: t });
await shot("login", "/", { "GET /api/signup": { enabled: true } }, { loggedOut: true, viewport: { width: 1200, height: 720 }, selector: "form.card",
  marks: [[1, css("#email")], [2, css("#password")], [3, btn("Sign in")], [4, btn(/Create an account/)]] });
await shot("signup", "/", { "GET /api/signup": { enabled: true } }, { loggedOut: true, viewport: { width: 1200, height: 820 }, selector: "form.card",
  act: p => p.getByRole("button", { name: /Create an account/ }).click(), marks: [[1, css("#su-b")], [2, css("#su-g")], [3, css("#su-n")], [4, css("#su-e")], [5, btn("Create account")]] });
await shot("dashboard", "/", R, { full: true, marks: [[1, kpi("Sales today")], [2, kpi("Open orders")], [3, kpi("Receivables")], [4, kpi("Collections this month")], [5, kpi("Low stock")],
  [6, kpi("Open purchase orders")], [7, card("Daily sales")], [8, card("Where orders come from")], [9, card("Receivables by age")], [10, card("Credit used vs limit")],
  [11, card("Salespeople, month to date")], [12, card("Recent activity")], [13, txt("new WhatsApp orders")]] });
await shot("inbox", "/inbox", R, { viewport: { width: 1440, height: 980 }, marks: [[1, li("Mahalaxmi")], [2, css(".msg.in")], [3, css("#dr-g")], [4, css(".draft tbody tr")],
  [5, css(".draft .raw")], [6, css("#qty-0")], [7, css(".draft td.r.num")], [8, css(".draft .pill")], [9, css(".sum")], [10, css(".credit")], [11, btn("Confirm & reply on WhatsApp")],
  [12, btn("Not an order")], [13, css("#simtxt")]] });
await shot("inbox-hold", "/inbox", R, { viewport: { width: 1440, height: 900 }, act: p => p.getByRole("listitem").filter({ hasText: "Shiv Shakti" }).click(),
  marks: [[1, li("Shiv Shakti")], [2, css(".credit")], [3, txt("Oldest unpaid bill")], [4, btn("Confirm & reply on WhatsApp")], [5, btn("Approve override")], [6, btn("Ask for payment first")]] });
await shot("inbox-voice", "/inbox", R, { viewport: { width: 1440, height: 900 }, act: p => p.getByRole("listitem").filter({ hasText: "Om Sai" }).click(),
  marks: [[1, li("Om Sai")], [2, css(".msg.voice")], [3, btn("Play voice note")], [4, css(".draft tbody tr")], [5, txt("Not matched")], [6, css("#pick-3")], [7, btn("Skip line")], [8, txt("Pick or skip")]] });
await shot("orders", "/orders", R, { viewport: { width: 1440, height: 760 }, marks: [[1, css(".pipe")], [2, css(".filters")], [3, row("SO-1037")], [4, btn("Mark packed")],
  [5, css("#veh-34")], [6, btn("Dispatch & invoice")], [7, txt("Delivered + photo")], [8, btn("Proof photo")], [9, btn("New order")], [10, btn("Cancel")]] });
await shot("new-order", "/orders", R, { viewport: { width: 1440, height: 860 }, selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "New order" }).click(); await p.getByLabel("Customer").selectOption("3");
  await p.getByLabel("Item 1", { exact: true }).selectOption("1"); await p.getByLabel("Quantity 1").fill("12");
  await p.getByRole("button", { name: "Add item" }).click(); await p.getByLabel("Item 2", { exact: true }).selectOption("5"); await p.getByLabel("Quantity 2").fill("50"); },
  marks: [[1, css("#no-c")], [2, css("#no-s")], [3, css("#no-g")], [4, css("#no-p0")], [5, css("#no-q0")], [6, btn("Add item")], [7, txt("Estimate")], [8, txt("Approve if over credit limit")], [9, btn("Confirm order")]] });
await shot("inventory", "/inventory", R, { viewport: { width: 1440, height: 860 }, marks: [[1, css("#inv-g")], [2, btn("Transfer stock")], [3, btn("Add godown")], [4, btn("Add item")],
  [5, kpi("Stock value")], [6, kpi("Reserved for open orders")], [7, kpi("Below reorder level")], [8, row("RC40")], [9, css("tbody tr .meter")], [10, btn("Stock detail")], [11, p => p.getByRole("button", { name: "Adjust", exact: true })]] });
await shot("transfer", "/inventory", R, { selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "Transfer stock" }).click(); await p.locator("#tr-p").selectOption("7"); await p.getByLabel("Quantity").fill("6"); },
  marks: [[1, css("#tr-f")], [2, css("#tr-t")], [3, css("#tr-p")], [4, css("#tr-q")], [5, txt("free in the source godown")], [6, btn("Transfer")]] });
await shot("purchases", "/purchases", R, { full: true, marks: [[1, btn("New purchase order")], [2, btn("Add supplier")], [3, kpi("Items to reorder")], [4, kpi("Open purchase orders")], [5, kpi("Late deliveries")],
  [6, card("Reorder suggestions")], [7, btn("Order all suggested")], [8, p => p.getByRole("button", { name: "Order", exact: true })], [9, row("PO-300")], [10, css(".pill.p-info")], [11, card("Suppliers")]] });
await shot("grn", "/purchases", R, { selector: ".modal", act: async p => {
  await p.getByRole("row").filter({ hasText: "PO-300" }).getByRole("button", { name: "Open" }).click();
  await p.getByLabel("Quantity received for RC40").fill("40"); await p.getByLabel("Quantity received for FEX").fill("20");
  await p.getByLabel("Supplier invoice no.").fill("SS/2026/889"); },
  marks: [[1, css(".modal .pill")], [2, css(".modal tbody tr")], [3, css("#rx-q91")], [4, css("#rx-inv")], [5, btn("Save goods receipt")], [6, btn("Cancel PO")]] });
await shot("customers", "/customers", R, { viewport: { width: 1440, height: 760 }, marks: [[1, css("#cq")], [2, btn("Add customer")], [3, row("Kumar Contractors")], [4, txt("Special rates: M63")],
  [5, css("tbody .meter")], [6, p => p.getByRole("row").filter({ hasText: "Shiv Shakti" }).locator(".pill")], [7, btn("Edit credit")], [8, btn("Details")], [9, btn("Special rates")]] });
await shot("special-rates", "/customers", { ...R, "GET /api/customers/6/prices": [{ productId: 7, sku: "RC40", name: "RCCB", rate: 2450 }, { productId: 6, sku: "M63", name: "MCB 63A", rate: 660 }] },
  { selector: ".modal", act: p => p.getByRole("row").filter({ hasText: "Kumar Contractors" }).getByRole("button", { name: "Special rates" }).click(),
    marks: [[1, css("#sp-p0")], [2, css("#sp-r0")], [3, btn("Add rate")], [4, btn("Save rates")]] });
await shot("collections", "/collections", R, { full: true, marks: [[1, kpi("Total receivable")], [2, kpi("Over 60 days")], [3, kpi("Collected today")], [4, p => p.locator("thead th").nth(3)],
  [5, row("Shiv Shakti")], [6, btn("Send reminder")], [7, btn("Record payment")], [8, card("Receipts today")]] });
await shot("payment", "/collections", R, { selector: ".modal", act: async p => {
  await p.getByRole("row").filter({ hasText: "Shiv Shakti" }).getByRole("button", { name: "Record payment" }).click();
  await p.getByLabel("Amount (₹)").fill("24600"); await p.getByLabel(/Reference/).fill("UTR 4471 2290 1183"); },
  marks: [[1, css("#pamt")], [2, css("#pmode")], [3, css("#pref")], [4, btn("Save receipt")]] });
await shot("field", "/field", R, { full: true, marks: [[1, card("Team on the move")], [2, txt("Live")], [3, txt("Where now")], [4, txt("Today's route")], [5, card("Amit Jadhav")],
  [6, card("Visits today")], [7, txt("Map")], [8, card("Deliveries today")], [9, txt("Delivered + photo")], [10, btn("Proof photo")]] });
await shot("tally", "/tally", R, { full: true, marks: [[1, btn(/Push 3 vouchers/)], [2, kpi("Waiting to post")], [3, kpi("Posted today")], [4, kpi("Failed")], [5, card("Queue")],
  [6, card("Recently posted")], [7, card("Pull from Tally")], [8, txt("Also set stock")], [9, btn("Pull items and customers")], [10, card("Ledger mapping")]] });
await shot("team", "/team", R, { viewport: { width: 1440, height: 640 }, marks: [[1, btn("Add person")], [2, p => p.locator("thead th").nth(1)], [3, p => p.locator("thead th").nth(3)], [4, css(".pill")], [5, btn("Remove access")]] });
const PH = pharma();
await shot("pharma-licence", "/inbox", PH, { viewport: { width: 1440, height: 820 }, marks: [[1, li("Lifeline")], [2, css(".banner")], [3, css(".draft tbody tr")], [4, btn("Confirm & reply on WhatsApp")], [5, css("#dr-g")]] });
await shot("pharma-inventory", "/inventory", PH, { full: true, marks: [[1, kpi("Expired")], [2, p => p.locator("thead th", { hasText: "Next expiry" })], [3, txt("120 expired")], [4, txt("Rx")],
  [5, card("Expired and expiring")], [6, p => p.locator(".card .pill.p-bad")], [7, p => p.locator(".card .pill.p-warn")], [8, btn("Stock detail")]] });
await shot("pharma-batches", "/inventory", PH, { selector: ".modal", act: p => p.getByRole("row").filter({ hasText: "PCM650" }).getByRole("button", { name: "Stock detail" }).click(),
  marks: [[1, p => p.locator(".modal table").first()], [2, p => p.locator(".modal table").nth(1).locator("tbody tr").first()], [3, p => p.locator(".modal table").nth(1).locator("tbody tr").nth(1)], [4, txt("45 days left")]] });
await shot("pharma-grn", "/purchases", PH, { selector: ".modal", act: async p => {
  await p.getByRole("button", { name: "Open" }).click(); await p.getByLabel("Quantity received for INS30").fill("50");
  await p.getByLabel("Batch number for INS30").fill("IN27A01"); await p.getByLabel("Expiry for INS30").fill("2027-11-30"); },
  marks: [[1, css("#rx-q191")], [2, css("#rx-b191")], [3, css("#rx-e191")], [4, btn("Save goods receipt")]] });
const salesMe = { ...D.me, name: "Amit Jadhav", role: "SALES" };
const PHONE = { device: { ...devices["Pixel 7"] }, viewport: { width: 412, height: 915 } };
await shot("phone-inbox", "/inbox", R, { ...PHONE });
await shot("phone-field", "/field", { ...R, "GET /api/me": salesMe, "GET /api/field/visits/today": D.visits.slice(1, 2) }, { ...PHONE, marks: [[1, btn("Share while on duty")], [2, css("#ci-c")], [3, btn("Check in")]] });
await shot("phone-dashboard", "/", R, { ...PHONE });
writeFileSync("/home/claude/demo-pdf/marks.json", JSON.stringify(MARKS, null, 1));
await browser.close();
