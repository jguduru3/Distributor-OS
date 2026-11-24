// Demo data for screenshots (fictional business, matches the seeded demo story)
const iso = (d, h = 10, m = 0) => { const x = new Date("2026-11-24T00:00:00+05:30"); x.setDate(x.getDate() + d); x.setHours(h, m); return x.toISOString(); };
export const me = { id: 1, name: "Datta Kulkarni", role: "OWNER", tenantName: "Shree Datta Electricals", simulateEnabled: true };
const days = []; let v = 300000;
for (let i = 30; i >= 0; i--) { const d = new Date("2026-11-24"); d.setDate(d.getDate() - i); if (d.getDay() === 0) continue;
  const seed = Math.sin(i * 7.3) * 0.5 + 0.5; v = 290000 + seed * 170000 + (30 - i) * 2600 + (d.getDay() === 1 ? 60000 : 0);
  days.push({ day: d.toISOString().slice(0, 10), value: i === 0 ? 223000 : Math.round(v) }); }
export const dashboard = {
  kpis: { salesToday: 223000, ordersToday: 5, salesSameDayLastWeek: 448000, openOrders: 3, openOrderValue: 76259, receivables: 1307000,
    overdue30: 519000, collectedMtd: 3870000, salesMtd: 7724000, newMessages: 4, tallyPending: 1 },
  lowStock: [{ sku: "RC40", name: "RCCB", free: 16, reorderLevel: 30 }, { sku: "FEX", name: "Exhaust", free: 14, reorderLevel: 20 }],
  dailySales: days,
  sources: [{ source: "WHATSAPP", value: 5380000 }, { source: "SALESPERSON", value: 2870000 }, { source: "PHONE", value: 1020000 }],
  aging: [{ label: "0-30 d", value: 790000, bills: 9 }, { label: "31-60 d", value: 260000, bills: 4 }, { label: "61-90 d", value: 236000, bills: 2 }, { label: "90+ d", value: 24600, bills: 1 }],
  creditRisk: [{ id: 5, name: "Shiv Shakti Traders", limit: 100000, exposure: 92000 }, { id: 1, name: "Mahalaxmi Electricals", limit: 500000, exposure: 369100 },
    { id: 7, name: "Royal Switchgear Centre", limit: 250000, exposure: 139935 }, { id: 8, name: "Ganesh Hardware", limit: 80000, exposure: 44321 }, { id: 2, name: "Om Sai Electric & Hardware", limit: 200000, exposure: 103200 }],
  salespeople: [{ id: 3, name: "Amit Jadhav", target: 2400000, achieved: 1850000 }, { id: 4, name: "Neha Kulkarni", target: 2000000, achieved: 1610000 }, { id: 5, name: "Rohan Deshmukh", target: 3200000, achieved: 2120000 }],
  activity: [
    { at: iso(0, 11, 23), message: "2 vouchers posted to TallyPrime" }, { at: iso(0, 11, 17), message: "SO-1037 dispatched on MH12 AB 4521, INV-2305 raised, driver alerted on WhatsApp" },
    { at: iso(0, 11, 11), message: "SO-1037 confirmed for Mahalaxmi Electricals (Rs 98,674, whatsapp)" }, { at: iso(0, 10, 58), message: "New WhatsApp message from 919881066006" },
    { at: iso(0, 10, 55), message: "Rohan checked in at Kumar Contractors site, Baner" }, { at: iso(0, 10, 31), message: "Neha checked in at Royal Switchgear Centre" },
    { at: iso(0, 9, 14), message: "Rs 47,600 received from Royal Switchgear Centre by NEFT" }],
  expiry: { batches: 0, expiredValue: 0, expiring90Value: 0 }, purchases: { open: 1, openValue: 121304, late: 0 },
};
export const inbox = [
  { id: 1, phone: "919822041001", status: "NEW", customer: "Mahalaxmi Electricals", town: "Hadapsar", preview: "Good morning bhaiya, today's order:\n1.5 wire - 20 coil\n2.5 wire - 10 coil", lastMessageAt: iso(0, 10, 42) },
  { id: 2, phone: "919011054005", status: "NEW", customer: "Shiv Shakti Traders", town: "Chakan", preview: "Sir urgent\n2 fan 1200mm\n1.5 wire 5 coil", lastMessageAt: iso(0, 10, 51) },
  { id: 3, phone: "919881066006", status: "NEW", customer: "Kumar Contractors (Baner project)", preview: "Site order Baner project:\nRCCB 40A 4 pole x 30", lastMessageAt: iso(0, 10, 58) },
  { id: 4, phone: "919890112002", status: "NEW", customer: "Om Sai Electric & Hardware", kind: "VOICE", preview: "[Voice note]\nNeed 6A switch 10 box, 16A socket 5 box", lastMessageAt: iso(0, 11, 2) },
  { id: 5, phone: "919766030003", status: "CONVERTED", customer: "Patil Electricals", preview: "Order SO-1034 confirmed. Total Rs 29,601 incl. GST.", lastMessageAt: iso(0, 8, 52), orderNumber: 1034 },
];
const msg = (id, body, t, dir = "IN", extra = {}) => ({ id, direction: dir, body, kind: "TEXT", createdAt: t, ...extra });
export const threads = {
  1: { ...inbox[0], customerId: 1, tier: "Tier A", messages: [msg(10, "Good morning bhaiya, today's order:\n1.5 wire - 20 coil\n2.5 wire - 10 coil\n32A MCB - 100 pcs\nRCCB 40A - 4\nLED 9W - 15 pkt\nPlease send by evening 🙏", iso(0, 10, 42))] },
  2: { ...inbox[1], customerId: 5, tier: "Tier C", messages: [msg(11, "Sir urgent\n2 fan 1200mm\n1.5 wire 5 coil\nexhaust fan 6 pcs\nPayment next week pakka", iso(0, 10, 51))] },
  4: { ...inbox[3], customerId: 2, tier: "Tier B", messages: [msg(12, "[Voice note]\nNeed 6A switch 10 box, 16A socket 5 box, LED panel 15W 40 pcs and changeover switch 63A x 2", iso(0, 11, 2), "IN", { kind: "VOICE", mediaPath: "tenants/1/media/v.ogg", mediaStatus: "DONE" })] },
};
const L = (raw, qty, productId, sku, name, rate, src, free, gst = 18) => ({ raw, qty, productId, sku, name, rate, gstRate: gst, priceSource: src, free });
export const drafts = {
  1: { godownId: 1, lines: [L("1.5 wire - 20 coil", 20, 1, "W15", "FR House Wire 1.5 sq mm", 1334, "Tier A -8%", 312), L("2.5 wire - 10 coil", 10, 2, "W25", "FR House Wire 2.5 sq mm", 2162, "Tier A -8%", 206),
    L("32A MCB - 100 pcs", 100, 5, "M32", "MCB 32A SP C-curve", 165.6, "Tier A -8%", 610), L("RCCB 40A - 4", 4, 7, "RC40", "RCCB 40A 4P 30mA", 2438, "Tier A -8%", 16),
    L("LED 9W - 15 pkt", 15, 9, "L9", "LED Bulb 9W (pack of 10)", 598, "Tier A -8%", 480)], credit: { limit: 500000, outstanding: 269100, openOrders: 0, oldestDays: 41 }, licence: {} },
  2: { godownId: 1, lines: [L("2 fan 1200mm", 2, 11, "F12", "Ceiling Fan 1200 mm", 1890, "List price", 95), L("1.5 wire 5 coil", 5, 1, "W15", "FR House Wire 1.5 sq mm", 1450, "List price", 312),
    L("exhaust fan 6 pcs", 6, 12, "FEX", "Exhaust Fan 200 mm", 980, "List price", 14)], credit: { limit: 100000, outstanding: 92000, openOrders: 0, oldestDays: 96 }, licence: {} },
  4: { godownId: 1, lines: [L("Need 6A switch 10 box", 10, 13, "SW6", "Modular Switch 6A (box of 20)", 532, "Tier B -5%", 144), L("16A socket 5 box", 5, 14, "SK16", "Modular Socket 6/16A (box of 10)", 845.5, "Tier B -5%", 66),
    L("LED panel 15W 40 pcs", 40, 10, "LP15", "LED Panel 15W Round", 294.5, "Tier B -5%", 260), { raw: "changeover switch 63A x 2", qty: 2 }], credit: { limit: 200000, outstanding: 103200, openOrders: 0, oldestDays: 27 }, licence: {} },
};
export const godowns = [{ id: 1, code: "MAIN", name: "Hadapsar godown", isDefault: true, stockValue: 4310000 }, { id: 2, code: "CHK", name: "Chakan branch", isDefault: false, stockValue: 360000 }];
const P = (id, sku, name, unit, category, listRate, reorderLevel, onHand, reserved, extra = {}) => ({ id, sku, name, unit, category, listRate, reorderLevel, onHand, reserved, free: onHand - reserved, gstRate: 18, ...extra });
export const inventory = [
  P(7, "RC40", "RCCB 40A 4P 30mA", "pc", "Switchgear", 2650, 30, 32, 6), P(12, "FEX", "Exhaust Fan 200 mm", "pc", "Fans", 980, 20, 26, 0),
  P(3, "W40", "FR House Wire 4 sq mm", "coil (90 m)", "Wires", 3650, 25, 60, 0), P(8, "DB8", "Distribution Board 8-way DP", "pc", "Switchgear", 1850, 15, 40, 4),
  P(6, "M63", "MCB 63A DP", "pc", "Switchgear", 720, 30, 85, 0), P(2, "W25", "FR House Wire 2.5 sq mm", "coil (90 m)", "Wires", 2350, 60, 210, 4),
  P(14, "SK16", "Modular Socket 6/16A (box of 10)", "box", "Wiring devices", 890, 25, 70, 4), P(13, "SW6", "Modular Switch 6A (box of 20)", "box", "Wiring devices", 560, 40, 150, 6),
  P(1, "W15", "FR House Wire 1.5 sq mm", "coil (90 m)", "Wires", 1450, 80, 380, 8), P(5, "M32", "MCB 32A SP C-curve", "pc", "Switchgear", 180, 200, 640, 30),
];
export const pharmaInventory = [
  P(21, "AMX500", "Amoxicillin 500 mg (strip of 10)", "strip", "Antibiotic", 92, 200, 580, 0, { batchTracked: true, requiresLicence: true, nextExpiry: "2027-02-07", gstRate: 12 }),
  P(20, "PCM650", "Paracetamol 650 mg (strip of 15)", "strip", "Analgesic", 30.5, 500, 2220, 0, { batchTracked: true, nextExpiry: "2027-01-08", expired: 120, free: 2100, gstRate: 12 }),
  P(23, "PAN40", "Pantoprazole 40 mg (strip of 15)", "strip", "Gastro", 105, 200, 590, 0, { batchTracked: true, requiresLicence: true, nextExpiry: "2026-12-24", gstRate: 12 }),
  P(25, "INS30", "Insulin 30/70 (10 ml vial)", "vial", "Diabetes", 145, 40, 115, 0, { batchTracked: true, requiresLicence: true, nextExpiry: "2027-01-23", gstRate: 5 }),
  P(24, "ORS", "ORS sachet 21 g (box of 25)", "box", "OTC", 230, 60, 140, 0, { batchTracked: true, nextExpiry: "2027-08-01", gstRate: 12 }),
];
export const pharmaExpiring = [
  { id: 1, sku: "PCM650", name: "Paracetamol 650 mg (strip of 15)", batchNo: "PC24A11", expiryDate: "2026-11-04", godown: "Main store", onHand: 120, daysLeft: -20, value: 3660 },
  { id: 2, sku: "PAN40", name: "Pantoprazole 40 mg (strip of 15)", batchNo: "PN25F01", expiryDate: "2026-12-24", godown: "Main store", onHand: 90, daysLeft: 30, value: 9450 },
  { id: 3, sku: "PCM650", name: "Paracetamol 650 mg (strip of 15)", batchNo: "PC25B07", expiryDate: "2027-01-08", godown: "Main store", onHand: 600, daysLeft: 45, value: 18300 },
  { id: 4, sku: "INS30", name: "Insulin 30/70 (10 ml vial)", batchNo: "IN25H30", expiryDate: "2027-01-23", godown: "Cold room (2-8 °C)", onHand: 35, daysLeft: 60, value: 5075 },
  { id: 5, sku: "AMX500", name: "Amoxicillin 500 mg (strip of 10)", batchNo: "AM25C02", expiryDate: "2027-02-07", godown: "Main store", onHand: 180, daysLeft: 75, value: 16560 },
];
export const pcmDetail = { id: 20, sku: "PCM650", name: "Paracetamol 650 mg (strip of 15)", batchTracked: true,
  godowns: [{ godownId: 11, godown: "Main store", onHand: 2220, reserved: 0 }, { godownId: 12, godown: "Cold room (2-8 °C)", onHand: 0, reserved: 0 }],
  batches: [{ id: 1, batchNo: "PC24A11", expiryDate: "2026-11-04", onHand: 120, reserved: 0, godown: "Main store", godownId: 11, expired: true, daysLeft: -20 },
    { id: 2, batchNo: "PC25B07", expiryDate: "2027-01-08", onHand: 600, reserved: 0, godown: "Main store", godownId: 11, expired: false, daysLeft: 45 },
    { id: 3, batchNo: "PC25D19", expiryDate: "2027-12-29", onHand: 1500, reserved: 0, godown: "Main store", godownId: 11, expired: false, daysLeft: 400 }] };
export const orders = [
  { id: 37, number: 1037, status: "CONFIRMED", source: "WHATSAPP", total: 98674, createdAt: iso(0, 11, 11), customer: "Mahalaxmi Electricals", summary: "20x W15, 10x W25, 100x M32, 4x RC40, 15x L9", backorder: 0 },
  { id: 36, number: 1036, status: "CONFIRMED", source: "WHATSAPP", total: 33536, createdAt: iso(0, 9, 5), customer: "Royal Switchgear Centre", summary: "6x RC40, 4x DB8, 40x M16", backorder: 0 },
  { id: 35, number: 1035, status: "CONFIRMED", source: "SALESPERSON", total: 13122, createdAt: iso(0, 9, 0), customer: "Ganesh Hardware", summary: "6x SW6, 4x SK16, 10x CD20", backorder: 0 },
  { id: 34, number: 1034, status: "PACKED", source: "WHATSAPP", total: 29601, createdAt: iso(0, 8, 52), customer: "Patil Electricals", summary: "8x W15, 4x W25, 30x M32", backorder: 0 },
  { id: 33, number: 1033, status: "DISPATCHED", source: "PHONE", total: 42008, createdAt: iso(0, 8, 30), customer: "New India Lighting", summary: "10x F12, 20x L9, 40x LP15", backorder: 0, vehicle: "MH12 AB 4521", invoice: "INV-2303" },
  { id: 32, number: 1032, status: "DELIVERED", source: "WHATSAPP", total: 25628, createdAt: iso(-1, 16), customer: "Om Sai Electric & Hardware", summary: "12x W15, 30x LP15", backorder: 0, invoice: "INV-2299", podPath: "tenants/1/pod/x.jpg" },
];
export const summary = [{ status: "CONFIRMED", count: 3, value: 145332 }, { status: "PACKED", count: 1, value: 29601 }, { status: "DISPATCHED", count: 1, value: 42008 }, { status: "DELIVERED", count: 4, value: 118300 }];
export const vehicles = [{ id: 1, regNo: "MH12 AB 4521", type: "Tata Ace", driver: "Raju Pawar" }, { id: 2, regNo: "MH12 CD 8890", type: "Bolero Pickup", driver: "Sameer Shaikh" }];
const C = (id, name, town, phone, creditLimit, tierCode, tierName, tierDiscount, salesperson, outstanding, oldestDays, openOrders, extra = {}) =>
  ({ id, name, town, phone, creditLimit, tierCode, tierName, tierDiscount, salesperson, outstanding, oldestDays, openOrders, exposure: outstanding + openOrders, ...extra });
export const customers = [
  C(6, "Kumar Contractors (Baner project)", "Baner", "919881066006", 800000, "A", "Tier A", 8, "Rohan Deshmukh", 396500, 63, 0, { specialSkus: "M63, RC40" }),
  C(1, "Mahalaxmi Electricals", "Hadapsar", "919822041001", 500000, "A", "Tier A", 8, "Amit Jadhav", 269100, 41, 98674),
  C(4, "New India Lighting", "Camp", "919823077004", 400000, "A", "Tier A", 8, "Neha Kulkarni", 168100, 52, 0),
  C(2, "Om Sai Electric & Hardware", "Kharadi", "919890112002", 200000, "B", "Tier B", 5, "Amit Jadhav", 103200, 27, 0),
  C(7, "Royal Switchgear Centre", "Pimpri", "919860521007", 250000, "B", "Tier B", 5, "Neha Kulkarni", 106400, 38, 33536),
  C(3, "Patil Electricals", "Wagholi", "919766030003", 150000, "B", "Tier B", 5, "Amit Jadhav", 42100, 34, 29601),
  C(5, "Shiv Shakti Traders", "Chakan", "919011054005", 100000, "C", "Tier C", 0, "Neha Kulkarni", 92000, 96, 0),
  C(8, "Ganesh Hardware", "Talegaon", "919527088008", 80000, "C", "Tier C", 0, "Neha Kulkarni", 31200, 29, 13122),
];
export const tiers = [{ code: "A", name: "Tier A", discount: 8 }, { code: "B", name: "Tier B", discount: 5 }, { code: "C", name: "Tier C", discount: 0 }];
export const aging = [
  { customerId: 6, customer: "Kumar Contractors (Baner project)", salesperson: "Rohan Deshmukh", d0: 184500, d30: 0, d60: 212000, d90: 0, total: 396500, oldestDays: 63 },
  { customerId: 5, customer: "Shiv Shakti Traders", salesperson: "Neha Kulkarni", d0: 44000, d30: 0, d60: 23400, d90: 24600, total: 92000, oldestDays: 96 },
  { customerId: 4, customer: "New India Lighting", salesperson: "Neha Kulkarni", d0: 96300, d30: 71800, d60: 0, d90: 0, total: 168100, oldestDays: 52 },
  { customerId: 1, customer: "Mahalaxmi Electricals", salesperson: "Amit Jadhav", d0: 182700, d30: 86400, d60: 0, d90: 0, total: 269100, oldestDays: 41 },
  { customerId: 7, customer: "Royal Switchgear Centre", salesperson: "Neha Kulkarni", d0: 47600, d30: 58800, d60: 0, d90: 0, total: 106400, oldestDays: 38 },
  { customerId: 3, customer: "Patil Electricals", salesperson: "Amit Jadhav", d0: 0, d30: 42100, d60: 0, d90: 0, total: 42100, oldestDays: 34 },
];
export const receipts = [{ id: 1, receipt: "RCPT-801", customer: "Royal Switchgear Centre", amount: 47600, mode: "NEFT", receivedAt: iso(0, 9, 14), appliedTo: "INV-2301" }];
export const field = {
  salespeople: [{ id: 3, name: "Amit Jadhav", beat: "Hadapsar – Kharadi – Wagholi", target: 2400000, visitsToday: 7, salesMtd: 1850000, collectedMtd: 1240000, lastCheckIn: "Om Sai Electric · 10:48" },
    { id: 4, name: "Neha Kulkarni", beat: "Pimpri – Chinchwad – Chakan", target: 2000000, visitsToday: 5, salesMtd: 1610000, collectedMtd: 980000, lastCheckIn: "Royal Switchgear · 10:31" },
    { id: 5, name: "Rohan Deshmukh", beat: "Projects & contractors", target: 3200000, visitsToday: 3, salesMtd: 2120000, collectedMtd: 1650000, lastCheckIn: "Kumar Contractors site · 10:55" }],
  deliveries: [{ id: 33, number: 1033, status: "DISPATCHED", total: 42008, customer: "New India Lighting", town: "Camp", vehicle: "MH12 AB 4521", vehicleType: "Tata Ace", driver: "Raju Pawar", invoice: "INV-2303" },
    { id: 32, number: 1032, status: "DELIVERED", total: 25628, customer: "Om Sai Electric & Hardware", town: "Kharadi", vehicle: "MH12 CD 8890", vehicleType: "Bolero Pickup", driver: "Sameer Shaikh", invoice: "INV-2299", deliveredAt: iso(0, 10, 5), podPath: "x" }],
};
export const visits = [{ id: 1, salesperson: "Rohan Deshmukh", customer: "Kumar Contractors (Baner project)", note: "Site needs 30 more RCCB next week", lat: 18.559, lng: 73.786, checkedInAt: iso(0, 10, 55) },
  { id: 2, salesperson: "Amit Jadhav", customer: "Om Sai Electric & Hardware", lat: 18.551, lng: 73.94, checkedInAt: iso(0, 10, 48) },
  { id: 3, salesperson: "Neha Kulkarni", customer: "Royal Switchgear Centre", note: "Collected NEFT details", lat: 18.627, lng: 73.80, checkedInAt: iso(0, 10, 31) }];
export const live = [{ userId: 3, name: "Amit Jadhav", role: "SALES", lat: 18.551, lng: 73.94, accuracy: 12, recordedAt: iso(0, 11, 20), ageSeconds: 45, pointsToday: 64 },
  { userId: 6, name: "Raju Pawar", role: "DELIVERY", lat: 18.515, lng: 73.879, accuracy: 8, recordedAt: iso(0, 11, 21), ageSeconds: 20, pointsToday: 51 },
  { userId: 5, name: "Rohan Deshmukh", role: "SALES", lat: 18.559, lng: 73.786, accuracy: 30, recordedAt: iso(0, 10, 58), ageSeconds: 1380, pointsToday: 28 }];
export const tally = { mode: "http", company: "Shree Datta Electricals 2026-27", autoSync: true,
  mapping: { salesLedger: "Sales @18% GST (Local)", cgstLedger: "CGST 9%", sgstLedger: "SGST 9%", bankLedger: "HDFC Bank" },
  queue: [{ id: 3, type: "SALES", ref: "INV-2305", party: "Mahalaxmi Electricals", amount: 98674 }, { id: 4, type: "RECEIPT", ref: "RCPT-802", party: "Shiv Shakti Traders", amount: 24600 },
    { id: 5, type: "PURCHASE", ref: "GRN-501", party: "Sure Switchgear Distributors", amount: 121304 }],
  failed: [], log: [{ id: 2, type: "SALES", ref: "INV-2304", party: "Mahalaxmi Electricals", amount: 58200, voucherNo: "SL/5121", postedAt: iso(0, 11, 23) },
    { id: 1, type: "RECEIPT", ref: "RCPT-801", party: "Royal Switchgear Centre", amount: 47600, voucherNo: "RC/5120", postedAt: iso(0, 9, 14) }],
  postedToday: 2, lastPullAt: iso(0, 9, 12), lastPullSummary: "15 items (1 new), 3 stock updates, 9 customers (1 new, 1 without mobile skipped)" };
export const users = [{ id: 1, email: "owner@demo.in", name: "Datta Kulkarni", role: "OWNER", active: true, monthlyTarget: 0 },
  { id: 2, email: "accounts@demo.in", name: "Priya Joshi", role: "ACCOUNTANT", active: true, monthlyTarget: 0 },
  { id: 3, email: "amit@demo.in", name: "Amit Jadhav", role: "SALES", active: true, monthlyTarget: 2400000, beat: "Hadapsar – Kharadi – Wagholi" },
  { id: 4, email: "neha@demo.in", name: "Neha Kulkarni", role: "SALES", active: true, monthlyTarget: 2000000, beat: "Pimpri – Chinchwad – Chakan" },
  { id: 5, email: "rohan@demo.in", name: "Rohan Deshmukh", role: "SALES", active: true, monthlyTarget: 3200000, beat: "Projects & contractors" },
  { id: 6, email: "raju@demo.in", name: "Raju Pawar", role: "DELIVERY", active: true, monthlyTarget: 0 }];
export const suggestions = [{ productId: 12, sku: "FEX", name: "Exhaust Fan 200 mm", reorderLevel: 20, free: 14, onOrder: 0, suggestedQty: 26, lastSupplierId: 2, lastRate: 760, listRate: 980 },
  { productId: 3, sku: "W40", name: "FR House Wire 4 sq mm", reorderLevel: 25, free: 18, onOrder: 0, suggestedQty: 32, lastSupplierId: 1, lastRate: 2950, listRate: 3650 }];
export const suppliers = [{ id: 1, name: "Volt Cables Pvt Ltd", phone: "919820011100", email: "orders@voltcables.example", gstin: "27AAACV1111A1Z1", leadDays: 4, openOrders: 0 },
  { id: 2, name: "Sure Switchgear Distributors", phone: "919822022200", email: "sales@sureswitch.example", leadDays: 2, openOrders: 1 },
  { id: 3, name: "Brightline Lighting", phone: "919823033300", email: "po@brightline.example", leadDays: 5, openOrders: 0 }];
export const purchases = [{ id: 9, number: 300, status: "SENT", total: 121304, expectedDate: "2026-11-26", supplier: "Sure Switchgear Distributors", godown: "Hadapsar godown", late: false, summary: "40x RC40, 30x FEX" },
  { id: 8, number: 299, status: "RECEIVED", total: 248260, expectedDate: "2026-11-18", supplier: "Volt Cables Pvt Ltd", godown: "Hadapsar godown", late: false, summary: "100x W15, 40x W25" }];
export const poDetail = { id: 9, number: 300, status: "SENT", total: 121304, supplier: "Sure Switchgear Distributors", godown: "Hadapsar godown", late: false, subtotal: 102800, tax: 18504,
  lines: [{ id: 91, productId: 7, sku: "RC40", name: "RCCB 40A 4P 30mA", batchTracked: false, qty: 40, receivedQty: 0, rate: 2100 }, { id: 92, productId: 12, sku: "FEX", name: "Exhaust Fan 200 mm", batchTracked: false, qty: 30, receivedQty: 0, rate: 760 }], receipts: [] };
export const pharmaPo = { id: 19, number: 41, status: "SENT", total: 6195, supplier: "Medisupply C&F Agency", godown: "Cold room (2-8 °C)", late: false, subtotal: 5900, tax: 295,
  lines: [{ id: 191, productId: 25, sku: "INS30", name: "Insulin 30/70 (10 ml vial)", batchTracked: true, qty: 50, receivedQty: 0, rate: 118 }], receipts: [] };
