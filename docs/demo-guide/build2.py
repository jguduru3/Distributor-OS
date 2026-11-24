"""DistributorOS client presentation guide (detailed). HTML -> PDF via Chromium."""
import html, json, pathlib

SH = pathlib.Path("/home/claude/demo-pdf/shots")
MARKS = json.loads(pathlib.Path("/home/claude/demo-pdf/marks.json").read_text())
E = html.escape
def img(name): return f"file://{SH / name}.png"

pages = []          # (section, html, cls)
toc = []            # (title, page_no)
def page(section, body, cls="", toc_title=None):
    pages.append((section, body, cls))
    if toc_title: toc.append((toc_title, len(pages)))

def shot(name, maxh=150, maxw=None):
    marks = "".join(f'<span class="mk" style="left:{m["x"]:.2f}%;top:{m["y"]:.2f}%">{m["n"]}</span>' for m in MARKS.get(name, []))
    style = f"max-height:{maxh}mm" + (f";max-width:{maxw}mm" if maxw else "")
    return f'<div class="shot"><img src="{img(name)}" style="{style}">{marks}</div>'

def legend(items):
    return '<ol class="legend">' + "".join(f'<li><span class="num">{i}</span><div><b>{E(t)}</b>{E(d)}</div></li>' for i, (t, d) in enumerate(items, 1)) + "</ol>"

from PIL import Image as _I
def annotated(section, title, lede, name, items, maxh=150, figw=None, legw="1fr", toc_title=None, maxw=None):
    n = len(MARKS.get(name, []))
    assert n == len(items), f"{name}: {n} marks vs {len(items)} legend items"
    w, h = _I.open(SH / f"{name}.png").size
    if w / h >= 1.74 and w > 2000:   # wide screen: image across the page, legend underneath
        page(section, f"""
      <div class="head"><h2>{E(title)}</h2><p class="lede">{E(lede)}</p></div>
      <div class="figwrap">{shot(name, 118)}</div>
      {legend(items).replace('class="legend"', 'class="legend cols3"')}""", toc_title=toc_title)
        return
    if figw is None or (w > 2000 and figw in ("1.6fr", "1.55fr", "1.3fr", "1.35fr", "1.4fr", "1.7fr")):
        figw = "2.1fr" if w > 2000 else (figw or "1fr")
    page(section, f"""
      <div class="head"><h2>{E(title)}</h2><p class="lede">{E(lede)}</p></div>
      <div class="annot" style="grid-template-columns:{figw} {legw}">
        <div class="figwrap">{shot(name, maxh, maxw)}</div>
        {legend(items)}
      </div>""", toc_title=toc_title)

def explainer(section, chapter, title, intro, steps, rules, benefits, users, toc_title):
    st = "".join(f"<li><span><b>{E(a)}</b> {E(b)}</span></li>" for a, b in steps)
    ru = "".join(f"<li>{E(r)}</li>" for r in rules)
    be = "".join(f"<li>{E(b)}</li>" for b in benefits)
    page(section, f"""
      <div class="chap">{E(chapter)}</div>
      <div class="head"><h2>{E(title)}</h2><p class="lede">{E(intro)}</p></div>
      <div class="explain">
        <div><h4>How it works</h4><ol class="steps-list">{st}</ol></div>
        <div class="side">
          <div class="box rules"><h3>Business rules the system enforces</h3><ul>{ru}</ul></div>
          <div class="box benefits"><h3>What the business gains</h3><ul>{be}</ul></div>
          <div class="users"><b>Used by:</b> {E(users)}</div>
        </div>
      </div>""", toc_title=toc_title)

# =============================================================== COVER
page("", f"""
  <div class="cover">
    <div class="cover-text">
      <div class="brand"><span class="logo">D</span>DistributorOS</div>
      <h1>The operating system for wholesale distribution</h1>
      <p class="sub">Product walkthrough: every module, screen and workflow explained</p>
      <p class="tags">For distributors and wholesalers in FMCG, electricals, pharma and building materials</p>
      <div class="cover-meta"><span>November 2026</span><span>Presented by Truerenewables</span></div>
    </div>
    <div class="cover-art"><img class="c1" src="{img('dashboard')}"><img class="c2" src="{img('phone-inbox')}"></div>
  </div>""", "cover-page")

page("Contents", "<!--TOC-->", "toc-page")

# =============================================================== EXECUTIVE SUMMARY
page("Introduction", """
  <div class="chap">Introduction</div>
  <div class="head"><h2>DistributorOS in one page</h2>
  <p class="lede">DistributorOS is a cloud application that runs the daily operations of a wholesale distributor: taking orders, holding stock, controlling credit, delivering goods, collecting money and keeping the books in Tally up to date. It is built around the way Indian distributors already work, with WhatsApp at the centre.</p></div>
  <div class="two">
    <div class="box"><h3>What it does</h3><ul>
      <li><b>Reads orders straight from WhatsApp</b>, including voice notes and photos of handwritten lists, and turns them into priced sales orders.</li>
      <li><b>Reserves stock the moment an order is confirmed</b>, across every godown, so the same goods are never promised twice.</li>
      <li><b>Applies each customer's prices and checks their credit</b> before an order goes through, and holds risky orders for the owner.</li>
      <li><b>Runs dispatch and delivery</b> with vehicles, driver alerts on WhatsApp and photo proof of delivery.</li>
      <li><b>Tracks every rupee owed</b> by age, records payments against the oldest bills and sends reminders.</li>
      <li><b>Manages purchasing</b> from reorder suggestions to goods receipt.</li>
      <li><b>Shows where the field team is</b>, live, with check-ins and routes.</li>
      <li><b>Keeps Tally in sync</b> in both directions, without retyping.</li>
    </ul></div>
    <div class="box"><h3>Why it matters</h3><ul>
      <li><b>No more retyping.</b> Orders that today are read off WhatsApp and typed into Tally are captured once and flow through to the accounts automatically.</li>
      <li><b>Fewer stock disputes.</b> Salespeople see free stock, not just stock on hand, so they stop promising goods that are already sold.</li>
      <li><b>Less bad debt.</b> No order slips past a customer's credit limit or a 90-day-old bill without the owner deciding.</li>
      <li><b>Faster collections.</b> Every receivable is visible by age, and reminders go out in a tap.</li>
      <li><b>Control without being in the office.</b> The owner sees sales, stock, money and the team from a phone.</li>
      <li><b>Compliance built in.</b> GST on every line, batch and expiry tracking, and drug-licence checks for pharma.</li>
    </ul></div>
  </div>
  <div class="pillars">
    <div><b>WhatsApp orders</b><span>Text, voice, photos</span></div>
    <div><b>Inventory</b><span>Godowns, batches, expiry</span></div>
    <div><b>Pricing and credit</b><span>Tiers, special rates, limits</span></div>
    <div><b>Dispatch and delivery</b><span>Vehicles, proof photo</span></div>
    <div><b>Collections</b><span>Ageing, receipts, reminders</span></div>
    <div><b>Purchases</b><span>Reorder to goods receipt</span></div>
    <div><b>Field force</b><span>Live location, check-ins</span></div>
    <div><b>Tally</b><span>Two-way sync</span></div>
  </div>""", toc_title="DistributorOS in one page")

challenges = [
    ("Orders arrive on WhatsApp, calls and through salespeople, in every format", "Every WhatsApp message, voice note and photo lands in one inbox and is converted into a draft sales order automatically", "Order entry drops from minutes to seconds; nothing is missed in a busy chat"),
    ("Staff retype every order and payment into Tally", "Invoices, receipts and purchases are posted to Tally automatically, exactly once", "No double entry, no typing mistakes, books up to date the same day"),
    ("Stock promised to one customer is sold to another", "Stock is reserved at confirmation; everyone sees free stock per godown", "Shortages are known before the customer is told yes"),
    ("Goods go out to customers who are already over their limit", "Credit limit, current exposure and oldest unpaid bill are checked on every order", "Risky orders wait for the owner instead of becoming bad debt"),
    ("Each customer has a different price; staff get it wrong", "Price tiers and customer-specific project rates apply automatically", "Consistent pricing, protected margins"),
    ("Collections depend on salespeople's memory", "Receivables by age, one-tap WhatsApp reminders, payments matched to the oldest bills", "Shorter collection cycle, fewer disputes"),
    ("No view of where salespeople and vans are", "Live location, shop check-ins, today's route, delivery photos", "Accountability in the field, proof for every delivery"),
    ("Expired medicines are sold or written off late; licences unchecked", "Batch and expiry tracking, first-expiry-first-out picking, drug-licence check", "Less expiry loss, regulatory compliance"),
]
rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in challenges)
page("Introduction", f"""
  <div class="chap">Introduction</div>
  <div class="head"><h2>The problems we solve</h2>
  <p class="lede">These are the daily problems we heard from distributors. Each one maps to a specific part of DistributorOS that is shown in detail later in this document.</p></div>
  <table class="ps"><thead><tr><th>The problem today</th><th>What DistributorOS does</th><th>The result</th></tr></thead><tbody>{rows}</tbody></table>""",
     toc_title="The problems we solve")

# module map diagram
mods = [("WhatsApp orders", 120, 40), ("Sales orders", 120, 150), ("Inventory and godowns", 120, 260),
        ("Customers and credit", 760, 40), ("Collections", 760, 150), ("Purchases", 760, 260),
        ("Field and delivery", 300, 330), ("Tally sync", 580, 330)]
svg = ['<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a96a8"/></marker></defs>']
cx, cy, cw, ch = 380, 150, 220, 110
for t, x, y in mods:
    w, h = 200, 54
    mx, my = x + w / 2, y + h / 2
    tx, ty = cx + cw / 2, cy + ch / 2
    svg.append(f'<line x1="{mx}" y1="{my}" x2="{tx}" y2="{ty}" stroke="#c4cedb" stroke-width="1.5"/>')
for t, x, y in mods:
    svg.append(f'<g><rect x="{x}" y="{y}" width="200" height="54" rx="10" fill="#fff" stroke="#9fbde6" stroke-width="1.4"/><text x="{x+100}" y="{y+32}" class="t">{E(t)}</text></g>')
svg.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="#256abf"/><text x="{cx+cw/2}" y="{cy+48}" class="t w">One database</text><text x="{cx+cw/2}" y="{cy+72}" class="s w">stock · customers · money</text>')
svg.append('<text x="490" y="20" class="s">Owner dashboard and reports read from the same live data</text>')
page("Introduction", f"""
  <div class="chap">Introduction</div>
  <div class="head"><h2>How the modules fit together</h2>
  <p class="lede">All modules share one live database. A WhatsApp order reserves stock in Inventory, checks Customers and credit, creates an invoice in Sales orders, appears in Collections when it is due, and is posted to Tally. There are no exports between modules and no end-of-day reconciliation.</p></div>
  <svg viewBox="0 0 980 400" class="diagram map">{''.join(svg)}</svg>
  <div class="mini3">
    <div><b>Live everywhere</b>A change made on the phone by a salesperson is visible on the owner's dashboard immediately.</div>
    <div><b>One record per thing</b>Each customer, item and bill exists once; every screen reads the same numbers.</div>
    <div><b>Separate per business</b>Each distributor's data is kept separate; one business can never see another's.</div>
  </div>""", toc_title="How the modules fit together")

# roles
R = [("See the dashboard", 1, 1, 1, 0), ("Convert WhatsApp messages into orders", 1, 1, "Own customers", 0), ("Approve orders over the credit limit", 1, 0, 0, 0),
     ("Book orders from a visit or a phone call", 1, 1, 1, 0), ("Pack, dispatch, confirm delivery", 1, 1, 0, 1), ("See stock and free stock", 1, 1, 1, 0),
     ("Adjust stock, transfer between godowns", 1, 1, 0, 0), ("Create items and godowns", 1, 0, 0, 0), ("Set credit limits, price tiers, special rates, licences", 1, 1, "View only", 0),
     ("Raise purchase orders, receive goods", 1, 1, 0, 0), ("Record payments, send reminders", 1, 1, 1, 0), ("Share live location, check in at shops", "See all", "See all", 1, 1),
     ("Run Tally sync and pull from Tally", 1, 1, 0, 0), ("Add people and remove access", 1, 0, 0, 0)]
def cell(v):
    if v == 1: return '<td class="yes">✓</td>'
    if v == 0: return '<td class="no">–</td>'
    return f'<td class="part">{E(v)}</td>'
rr = "".join(f"<tr><th>{E(r[0])}</th>{''.join(cell(v) for v in r[1:])}</tr>" for r in R)
page("Introduction", f"""
  <div class="chap">Introduction</div>
  <div class="head"><h2>Who uses DistributorOS, and what each person can do</h2>
  <p class="lede">Everyone signs in with their own account and sees only the screens their job needs. Permissions are enforced by the server on every action, not just hidden in the screen.</p></div>
  <div class="roles4">
    <div><b>Owner</b>Watches the numbers, approves credit exceptions, sets prices and limits, manages the team.</div>
    <div><b>Accountant / office</b>Converts orders, manages dispatch, records payments, runs purchasing and Tally.</div>
    <div><b>Salesperson</b>Books orders on visits, handles their customers' WhatsApp orders, collects payments, checks in at shops.</div>
    <div><b>Delivery staff</b>Sees packed and dispatched orders, confirms delivery with a photo, shares live location.</div>
  </div>
  <table class="roles"><thead><tr><th></th><th>Owner</th><th>Accountant</th><th>Salesperson</th><th>Delivery</th></tr></thead><tbody>{rr}</tbody></table>""",
     toc_title="Who uses it: roles and permissions")

# =============================================================== WORKFLOW
DEFS = '<defs><marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5b6675"/></marker></defs>'
def node(x, y, w, h, title, sub="", kind=""):
    return f"""<g class="n {kind}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>
      <text x="{x+w/2}" y="{y+h/2-(6 if sub else -5)}" class="t">{E(title)}</text>
      {f'<text x="{x+w/2}" y="{y+h/2+14}" class="s">{E(sub)}</text>' if sub else ''}</g>"""
def arrow(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="a" marker-end="url(#ah2)"/>'
W = 150
row1 = [("Customer message", "WhatsApp · call · visit", "src"), ("Draft order", "items matched, priced"), ("Checks", "stock · credit · licence", "gate"), ("Confirmed", "stock held, reply sent"), ("Packed", "")]
row2 = [("Dispatched", "invoice + driver alert"), ("Delivered", "photo proof"), ("Payment", "oldest bills first"), ("Tally", "vouchers posted", "tally")]
s = [DEFS]
xs1 = [20 + i * 190 for i in range(5)]
for (t, sb, *k), x in zip(row1, xs1): s.append(node(x, 30, W, 58, t, sb, k[0] if k else ""))
for i in range(4): s.append(arrow(xs1[i] + W, 59, xs1[i + 1] - 4, 59))
xs2 = [xs1[4] - i * 190 - 95 for i in range(4)]
for (t, sb, *k), x in zip(row2, xs2): s.append(node(x, 170, W, 58, t, sb, k[0] if k else ""))
s.append(f'<path d="M{xs1[4]+W/2},88 V128 H{xs2[0]+W/2} V166" class="a" fill="none" marker-end="url(#ah2)"/>')
for i in range(3): s.append(arrow(xs2[i], 199, xs2[i + 1] + W + 4, 199))
s.append(f'<path d="M{xs1[2]+W/2},88 V112" class="a dash" fill="none"/><text x="{xs1[2]+W/2+8}" y="106" class="al">if a check fails: credit hold, back-order or licence block</text>')
flow = f'<svg viewBox="0 0 980 240" class="diagram">{"".join(s)}</svg>'
steps10 = [
    ("Customer orders", "A retailer sends “1.5 wire - 20 coil, 32A MCB 100 pcs” on WhatsApp, leaves a voice note, sends a photo of a list, phones the office or orders through a salesperson."),
    ("Draft order", "The message is read line by line, each line matched to an item in your catalogue, and priced at that customer's rate."),
    ("Checks", "For every line: is it in stock in the chosen godown? Does the order push the customer over their credit limit? Are bills overdue? Does the item need a drug licence?"),
    ("Confirm", "One tap reserves the stock, records the order and sends a confirmation back to the customer on WhatsApp with quantities and total."),
    ("Pack", "The godown marks the order packed when goods are ready."),
    ("Dispatch", "Choose the vehicle. A GST invoice is raised, stock leaves the godown, the driver gets the drop list on WhatsApp and the customer is told the order is on the way."),
    ("Deliver", "The driver confirms delivery and takes a photo as proof, stored with the order."),
    ("Bill falls due", "The invoice appears in Collections, ageing day by day."),
    ("Payment", "A receipt is recorded (UPI, NEFT, cheque, cash) and automatically clears the oldest bills first."),
    ("Tally", "The sales invoice and the receipt are posted to Tally as vouchers, each exactly once."),
]
st = "".join(f"<li><b>{E(a)}.</b> {E(b)}</li>" for a, b in steps10)
page("Workflow", f"""
  <div class="chap">End-to-end workflow</div>
  <div class="head"><h2>From a WhatsApp message to an entry in Tally</h2>
  <p class="lede">This is the core flow of the business. Each step is handled by a module described later; here is how they connect.</p></div>
  {flow}
  <ol class="flowsteps">{st}</ol>""", toc_title="End-to-end: order to cash")

# =============================================================== DASHBOARD
explainer("Dashboard", "Module 1", "Owner dashboard",
  "The dashboard is the first screen the owner sees. It answers the questions an owner asks every morning: how much did we sell, what is still to go out, who owes us money, what is running out, and what is the team doing. Every number is live and comes from the same data the rest of the system uses.",
  [("Sales today", "is the value of all orders booked since midnight, compared with the same weekday last week so a slow day is obvious early."),
   ("Open orders", "shows how much has been confirmed but not yet dispatched, so the owner can push the godown."),
   ("Receivables", "is everything customers owe, with the amount over 30 days highlighted."),
   ("Collections this month", "shows money received against sales for the month."),
   ("Low stock", "lists items whose free stock is below their reorder level."),
   ("Charts", "show the daily sales trend for 30 working days, where orders come from (WhatsApp, salespeople, phone), receivables by age, and the five customers closest to their credit limit."),
   ("Team and activity", "show each salesperson's sales against their monthly target and a running feed of what is happening.")],
  ["Figures include GST, as invoiced", "Cancelled orders are excluded from sales", "Free stock excludes stock reserved for open orders and expired batches", "Credit used = unpaid invoices + confirmed orders not yet invoiced"],
  ["One screen instead of calls to the office and Tally reports", "Problems (slow sales, overdue money, stock-outs) are visible the same morning", "Works on the phone, so the owner is in control from anywhere"],
  "Owner, accountant and salespeople", toc_title="Module 1: Owner dashboard")
annotated("Dashboard", "The dashboard, explained", "Each numbered area on the screen is described on the right.", "dashboard", [
  ("Sales today", "Value of today's orders, with the same weekday last week for comparison."),
  ("Open orders", "Orders confirmed but not yet dispatched, and their value."),
  ("Receivables", "Total owed by customers; the red tag shows how much is over 30 days."),
  ("Collections this month", "Money received this month and its share of this month's sales."),
  ("Low stock", "Items below their reorder level, by code."),
  ("Open purchase orders", "Value on order with suppliers, and any late deliveries."),
  ("Daily sales", "Thirty working days of sales; today's point updates live. Hover any day for its value."),
  ("Where orders come from", "Share of business coming through WhatsApp, salespeople and phone."),
  ("Receivables by age", "How much is 0–30, 31–60, 61–90 and over 90 days old."),
  ("Credit used vs limit", "The five customers closest to their limit; red means over."),
  ("Salespeople", "Each person's sales this month against target (the tick)."),
  ("Recent activity", "Orders, dispatches, payments, check-ins and Tally postings as they happen."),
  ("New WhatsApp orders", "Shortcut to messages waiting to be converted.")], maxh=152, figw="1.2fr", legw="1fr")

# =============================================================== WHATSAPP
explainer("WhatsApp orders", "Module 2", "WhatsApp order capture",
  "Most retailers already order on WhatsApp. DistributorOS connects to your WhatsApp Business number, so every message from a customer arrives in one shared inbox. Text, voice notes and photos of handwritten lists are read automatically and turned into a draft sales order that is priced, checked against stock and credit, and ready to confirm in one tap.",
  [("Message arrives", "on your WhatsApp Business number and appears in the inbox against the customer, matched by phone number."),
   ("Voice notes and photos", "are converted to text: voice notes are transcribed (Hindi, Marathi or English), photos of written lists are read line by line."),
   ("Lines are matched", "to items in your catalogue. Each item can be taught the different ways retailers write it, for example “1.5 wire”, “wire 1.5 mm” and “1.5 sqmm wire”."),
   ("Quantities are read", "from phrases such as “20 coil”, “x 30”, “- 12” or “10 box”, ignoring specification numbers like 32A or 9W."),
   ("Prices are applied", "from the customer's price tier or their special project rate."),
   ("Stock and credit are checked", "and shown on the draft before anyone confirms."),
   ("Staff review and confirm", "Quantities can be changed, lines removed and unknown lines matched by hand."),
   ("Confirmation goes back", "to the customer on WhatsApp automatically, with items, total and any back-order.")],
  ["An order cannot be confirmed twice, even if two people tap at once", "Lines that could not be matched must be picked or skipped before confirming", "Only the owner can approve an order that exceeds the credit limit", "Prescription items need a valid drug licence on the customer", "Salespeople see only their own customers' chats"],
  ["Order entry in seconds instead of retyping", "No orders lost in long chats", "Correct price and stock check every time", "Customers get a clear written confirmation"],
  "Owner, accountant, salespeople", toc_title="Module 2: WhatsApp order capture")
annotated("WhatsApp orders", "A WhatsApp message becomes a priced sales order",
  "Mahalaxmi Electricals sends their morning order. The draft on the right was built automatically from the message in the middle.", "inbox", [
  ("Inbox", "Every customer conversation, newest and unconverted first. The red tag marks messages waiting to be converted."),
  ("The customer's message", "Exactly as received on WhatsApp."),
  ("Ship from", "Which godown the order will be fulfilled from; free stock below follows this choice."),
  ("Matched item", "Each line of the message becomes a line on the order, with the item's full catalogue name."),
  ("Original words", "The words from the message are shown under each line so staff can check the match."),
  ("Quantity", "Read from the message and editable before confirming."),
  ("Customer's price", "The rate for this customer, here Tier A at 8% off list. Special project rates override it."),
  ("Free stock", "Stock available after other open orders. A red tag would show a shortage."),
  ("Totals", "Subtotal of what is in stock, GST and order total."),
  ("Credit check", "Credit limit, what is already owed and on order, the position after this order and the oldest unpaid bill."),
  ("Confirm & reply", "Reserves the stock, creates the order and sends the confirmation to the customer on WhatsApp."),
  ("Not an order", "Clears greetings and general chat from the inbox."),
  ("Reply box", "Staff can type a free reply to the customer from here.")], maxh=150, figw="1.55fr")
annotated("WhatsApp orders", "Credit hold: when an order needs the owner's approval",
  "Shiv Shakti Traders already owe ₹92,000 against a ₹1,00,000 limit, with a bill 96 days old. This order would take them over the limit, so it is held.", "inbox-hold", [
  ("The customer", "Shiv Shakti Traders, Chakan, Tier C (list price)."),
  ("Credit hold", "The red box explains why: the position after this order exceeds the limit."),
  ("Oldest unpaid bill", "96 days overdue, which also raises a warning."),
  ("Confirm is blocked", "The order cannot be confirmed until someone decides."),
  ("Approve override", "Owner only. The approval is recorded against the owner's name in the activity log."),
  ("Ask for payment first", "Sends the customer a WhatsApp reminder with the amount due and the oldest bill, and leaves the order waiting.")])
annotated("WhatsApp orders", "Voice notes and items the system doesn't recognise",
  "Om Sai Electric sent a voice note. It was transcribed and read like a typed message. One line, a changeover switch, is not in the catalogue.", "inbox-voice", [
  ("The customer", "Om Sai Electric & Hardware, Tier B."),
  ("Transcribed voice note", "The text of the voice note, produced automatically."),
  ("Play voice note", "The original recording is kept and can be played at any time to check."),
  ("Matched lines", "Switches, sockets and panels were recognised, priced at Tier B and checked for stock."),
  ("Not matched", "“changeover switch 63A x 2” is not a catalogue item."),
  ("Pick an item", "Staff can choose the right catalogue item for the line..."),
  ("Skip line", "...or remove it, for example if the item is not stocked."),
  ("Why confirm is blocked", "The order cannot go through with an unresolved line, so nothing is silently dropped.")])

# =============================================================== ORDERS
explainer("Sales orders", "Module 3", "Sales orders, dispatch and delivery",
  "Every order, whether it came from WhatsApp, a salesperson's visit or a phone call, moves through the same four stages: Confirmed, Packed, Out for delivery and Delivered. The Sales orders screen shows the pipeline at a glance and lets the office and delivery staff move each order forward.",
  [("Book an order", "from a visit or a phone call with the New order form: choose the customer, the godown and the items. The same pricing, stock and credit rules apply as for WhatsApp."),
   ("Confirmed", "Stock is reserved. Anything not in stock is recorded as a back-order."),
   ("Packed", "The godown marks the order packed when goods are ready."),
   ("Dispatch and invoice", "Choose the vehicle. A GST invoice is numbered and raised, stock leaves the godown, the voucher is queued for Tally, the driver receives the drop list on WhatsApp and the customer is told the order is on the way."),
   ("Delivered", "The driver confirms delivery from the phone, with a photo of the goods or signed challan as proof."),
   ("Cancel", "Orders not yet dispatched can be cancelled by the office; reserved stock is released immediately.")],
  ["Orders move only forward through the stages, one step at a time", "Invoice numbers are sequential with no gaps or duplicates", "Dispatch takes exactly the reserved stock out of the godown", "Only jpeg or png photos up to 5 MB are accepted as proof", "Delivery staff cannot cancel orders or change prices"],
  ["Everyone knows the status of every order without calling", "Invoices and stock are always consistent", "Proof of delivery ends “we never received it” disputes", "Back-orders are visible instead of forgotten"],
  "Owner, accountant, salespeople (booking), delivery staff", toc_title="Module 3: Sales orders, dispatch and delivery")
annotated("Sales orders", "Sales orders: the order pipeline", "All orders in one list, filtered by stage, with the next action on each row.", "orders", [
  ("Pipeline", "Number and value of orders at each stage; Delivered shows today."),
  ("Filters", "Open, all, or a single stage."),
  ("An order", "Order number, customer, items in short form, source and value."),
  ("Mark packed", "Moves a confirmed order to Packed."),
  ("Choose vehicle", "The vehicle and driver for dispatch."),
  ("Dispatch & invoice", "Raises the GST invoice, takes stock out, alerts the driver and the customer, and queues the invoice for Tally."),
  ("Delivered + photo", "Confirms delivery with a photo taken on the phone. “No photo” is also allowed."),
  ("Proof photo", "Opens the stored delivery photo for any delivered order."),
  ("New order", "Book an order from a visit or a phone call."),
  ("Cancel", "Cancels an undispatched order and releases its stock.")], maxh=118, figw="1.7fr")
annotated("Sales orders", "Booking an order from a visit or a phone call", "The New order form uses the same pricing, stock and credit rules as WhatsApp orders.", "new-order", [
  ("Customer", "Search and choose the customer."),
  ("Taken by", "Salesperson visit or phone call, used in the order-source analysis."),
  ("Ship from", "The godown to fulfil from."),
  ("Item", "Each item shows its free stock in brackets."),
  ("Quantity", "A “short” warning appears if more than the free stock is ordered."),
  ("Add item", "Add as many lines as needed."),
  ("Estimate", "Value at the customer's tier, and how much of their credit limit is used."),
  ("Approve over limit", "Owner only: pre-approves the order if it exceeds the credit limit."),
  ("Confirm order", "Reserves stock and creates the order. If credit or stock rules stop it, the reason is shown here.")],
  maxh=150, figw="0.8fr", legw="1fr")

# =============================================================== INVENTORY
explainer("Inventory", "Module 4", "Inventory and godowns",
  "Inventory shows, for every item, how much is physically on hand, how much is already promised to customers, and how much is free to sell. Stock is held separately for each godown, so a branch's stock can't be sold from head office by mistake, and goods can be transferred between godowns with a record of every movement.",
  [("Free stock", "is on hand minus what open orders have reserved (and, for batch items, minus expired stock). This is the number salespeople sell against."),
   ("Godowns", "Any number of godowns or branches. View all together or one at a time."),
   ("Reorder level", "Each item has a reorder level; items below it sort to the top and feed purchase suggestions."),
   ("Stock detail", "shows each godown's on-hand and reserved quantities, and every batch for batch-tracked items."),
   ("Adjust stock", "for goods received without a purchase order, stock-count corrections, damage or returns, with a reason recorded."),
   ("Transfer", "moves free stock from one godown to another in one step; the transfer gets its own number."),
   ("Items", "The owner adds and edits items: code, unit, category, list price, GST rate, HSN, reorder level, whether it is batch-tracked, whether it needs a licence, and how retailers write it on WhatsApp.")],
  ["Stock can never go below what is already reserved for orders", "Two people can't sell the last unit to two customers; the system serialises them", "Reserved stock can't be transferred or adjusted away", "Every adjustment and transfer is logged with who, when and why"],
  ["Salespeople stop over-promising", "Branch stock is accurate and separate", "Shortages show up in time to reorder", "A clear trail for every stock movement"],
  "Owner and accountant (adjust, transfer, items); salespeople (view)", toc_title="Module 4: Inventory and godowns")
annotated("Inventory", "Inventory: free stock across godowns", "Items below their reorder level are sorted to the top.", "inventory", [
  ("Godown filter", "All godowns combined, or a single godown."),
  ("Transfer stock", "Move free stock between godowns."),
  ("Add godown", "Create a new godown or branch."),
  ("Add item", "Add an item to the catalogue (owner)."),
  ("Stock value", "Value of stock on hand at list price."),
  ("Reserved", "Value held for confirmed orders not yet dispatched."),
  ("Below reorder level", "How many items need reordering."),
  ("An item", "On hand, reserved and free, with the item code, unit and list price."),
  ("Cover vs reorder", "Free stock against the reorder level; red means below."),
  ("Stock detail", "Stock in each godown and each batch."),
  ("Adjust", "Record goods received, corrections or damage, with a reason.")], maxh=128, figw="1.7fr")
annotated("Inventory", "Transferring stock between godowns", "Six RCCBs are moved from the Hadapsar godown to the Chakan branch.", "transfer", [
  ("From", "The godown the stock leaves."),
  ("To", "The godown that receives it."),
  ("Item", "The item to move. For batch items, the batch is also chosen."),
  ("Quantity", "How many units to move."),
  ("Free in source", "Only free stock can be moved; stock reserved for orders stays put."),
  ("Transfer", "Moves the stock and records a numbered transfer.")], maxh=120, figw="0.75fr", legw="1fr")

# =============================================================== PHARMA
explainer("Pharma", "Module 5", "Batches, expiry and drug licences",
  "For medicines, food and other perishable goods, every batch is tracked with its batch number and expiry date. Orders automatically take stock from the batch that expires first, expired stock can never be sold, and stock nearing expiry is reported early enough to act. For prescription medicines, the customer's drug licence is checked on every order.",
  [("Batch-tracked items", "are marked on the item. Goods received for them must have a batch number and expiry date."),
   ("First expiry, first out", "When an order is confirmed, stock is reserved from the batch with the earliest expiry that is still valid, then the next one."),
   ("Expired stock", "stays visible in stock but is never offered for sale or reserved. It appears in red until returned or destroyed."),
   ("Expiry report", "lists everything expired or expiring within 90 days, with quantity, godown and value, so it can be returned to the supplier or sold in time."),
   ("Cold room", "Items such as insulin can be kept in a separate 2–8 °C godown."),
   ("Drug licence", "Customers have a licence number and validity date. Items marked as needing a licence (Schedule H / H1) can only be sold to customers whose licence is valid today."),
   ("Batch on the invoice", "Each order line records which batches it was supplied from.")],
  ["An expired batch can never be reserved, invoiced or dispatched", "Batches are always used in expiry order", "Prescription items are refused for customers with a missing or expired licence, with the reason shown", "These checks are enforced by the server, not only on the screen"],
  ["Lower write-offs from expired stock", "Regulatory compliance on prescription sales", "Full batch traceability for recalls", "Same simple screens as non-pharma items"],
  "Owner and accountant; salespeople see expiry on stock", toc_title="Module 5: Batches, expiry and licences (pharma)")
annotated("Pharma", "Batch and expiry tracking in inventory", "Sai Medico Distributors, a pharma distributor, with stock in a main store and a cold room.", "pharma-inventory", [
  ("Expired / expiring", "Value of expired stock, and of stock expiring in the next 90 days."),
  ("Next expiry", "Earliest valid expiry for each item."),
  ("Expired quantity", "Units that have expired and cannot be sold."),
  ("Rx", "Marks a prescription item that needs a drug licence to sell."),
  ("Expiry report", "Every batch expired or expiring within 90 days, with godown, quantity and value."),
  ("Expired", "This batch is past its expiry date."),
  ("Expiring soon", "Days left, highlighted when 30 or fewer."),
  ("Stock detail", "Opens the batches for an item.")], maxh=140, figw="1.4fr")
annotated("Pharma", "Inside an item: godowns and batches", "Paracetamol 650 mg has three batches; the oldest has expired.", "pharma-batches", [
  ("By godown", "Units on hand and reserved in each godown."),
  ("Expired batch", "PC24A11 expired 20 days ago. It will never be picked for an order."),
  ("Next batch to sell", "PC25B07 expires first among valid batches, so orders take from it first."),
  ("Days left", "Shown for batches expiring within 90 days.")], maxh=120, figw="0.85fr", legw="1fr")
annotated("Pharma", "Drug licence check on a prescription order", "Lifeline Chemists' licence expired on 14 November. Their order contains Azithromycin, a prescription item.", "pharma-licence", [
  ("The chemist", "Lifeline Chemists, Karve Nagar."),
  ("Licence warning", "The licence number and the date it expired; prescription items can't be sold until it is renewed."),
  ("Prescription item", "Azithromycin needs a valid licence. Paracetamol, an over-the-counter item, would be allowed."),
  ("Confirm is blocked", "The order cannot be confirmed. Updating the licence date under Customers unblocks it."),
  ("Ship from", "The godown, here the main store.")], maxh=130)

# =============================================================== PURCHASES
explainer("Purchases", "Module 6", "Purchases and goods receipt",
  "Purchases closes the loop on stock. The system suggests what to reorder and how much, the owner or office raises a purchase order and sends it to the supplier on WhatsApp, and when the goods arrive they are received against the order, which adds stock and posts a purchase voucher to Tally.",
  [("Reorder suggestions", "list items whose free stock plus what is already on order is below the reorder level, with a suggested quantity and the last supplier and rate."),
   ("Purchase order", "Choose the supplier, the godown to deliver to and an expected date; add items, quantities and rates. It is saved as a draft."),
   ("Send to supplier", "The PO is sent to the supplier on WhatsApp, item by item with rates and total."),
   ("Goods receipt", "When the goods arrive, enter what was received (all or part), the supplier's invoice number and, for batch items, batch number and expiry."),
   ("Stock in", "Received goods are added to the chosen godown immediately and become free to sell."),
   ("Tally", "A purchase voucher (purchase ledger, input CGST and SGST, supplier) is queued for Tally."),
   ("Suppliers", "are kept with WhatsApp number, email, GSTIN and lead time.")],
  ["You can't receive more than was ordered on any line", "Goods can only be received against a sent order", "Orders with goods received can't be cancelled", "Batch items can't be received without batch and expiry"],
  ["Reorders are based on real free stock, not guesswork", "Suppliers get clear written orders", "Stock and accounts update the moment goods arrive", "Late supplier deliveries are flagged"],
  "Owner and accountant", toc_title="Module 6: Purchases and goods receipt")
annotated("Purchases", "Purchases: from suggestion to purchase order", "Two items are below their reorder level; one purchase order is with a supplier.", "purchases", [
  ("New purchase order", "Raise a PO from scratch."),
  ("Add supplier", "Add a supplier with WhatsApp number, GSTIN and lead time."),
  ("Items to reorder", "How many items need reordering."),
  ("Open purchase orders", "Value on order with suppliers."),
  ("Late deliveries", "Orders past their expected date."),
  ("Reorder suggestions", "Free stock, what is on order, the reorder level and the suggested quantity."),
  ("Order all suggested", "Creates one PO with every suggested item."),
  ("Order", "Creates a PO for one item, pre-filled with the last supplier and rate."),
  ("A purchase order", "PO number, godown, supplier, expected date, items and value."),
  ("Status", "Draft, Sent, Part received, Received or Late."),
  ("Suppliers", "Contact details, lead time and open orders.")], maxh=150, figw="1.35fr")
annotated("Purchases", "Receiving goods against a purchase order", "Forty RCCBs and twenty of the thirty exhaust fans have arrived.", "grn", [
  ("Status", "The PO has been sent and is waiting for goods."),
  ("Order lines", "Ordered and already received quantities for each item."),
  ("Receive now", "What arrived today. A partial delivery leaves the rest open."),
  ("Supplier invoice no.", "Recorded on the goods receipt and the Tally voucher."),
  ("Save goods receipt", "Adds the stock to the godown and queues the purchase voucher for Tally."),
  ("Cancel PO", "Possible only while nothing has been received.")], maxh=118, figw="0.85fr", legw="1fr")

# =============================================================== CUSTOMERS
explainer("Customers", "Module 7", "Customers, pricing and credit",
  "Each customer carries everything needed to sell to them correctly: their price tier, any special project rates, their credit limit, their salesperson and, for pharma, their drug licence. These settings are applied automatically on every order, whoever takes it.",
  [("Price tiers", "such as Tier A (8% off), Tier B (5% off) and Tier C (list price). Each customer belongs to one tier."),
   ("Special rates", "Customer-specific prices for particular items, for example a contractor's project price, which override the tier."),
   ("Credit limit", "The maximum the customer may owe, counting unpaid bills and orders not yet invoiced."),
   ("Status", "Good, Watch (near the limit or bills over 60 days) or Hold (over the limit or bills over 90 days)."),
   ("Details", "Shop name, town, GSTIN, WhatsApp number, salesperson, drug licence number and validity."),
   ("New customers", "can be added from the Customers screen or straight from an unknown WhatsApp number, or pulled in from Tally.")],
  ["Only the owner and accountant can change limits, tiers and rates", "Every change to a credit limit is logged", "Customers pulled from Tally start at a zero limit, so their orders wait for approval until a limit is set"],
  ["The right price on every order, every time", "Credit risk controlled before goods leave", "Salespeople can't give unauthorised discounts"],
  "Owner and accountant (edit); salespeople (view)", toc_title="Module 7: Customers, pricing and credit")
annotated("Customers", "Customers: pricing and credit at a glance", "Every customer's tier, special rates, credit position and status.", "customers", [
  ("Search", "Find by name, town or phone."),
  ("Add customer", "Create a customer with tier and credit limit."),
  ("A customer", "Name, town, WhatsApp number and salesperson."),
  ("Special rates", "Items on which this customer has a project price."),
  ("Credit used", "Unpaid bills plus open orders against the limit."),
  ("Status", "Good, Watch or Hold. Shiv Shakti Traders is on Hold: bills over 90 days."),
  ("Edit credit", "Change the credit limit or price tier."),
  ("Details", "Town, GSTIN, salesperson and drug licence."),
  ("Special rates", "Set this customer's project prices.")], maxh=118, figw="1.7fr")
annotated("Customers", "Special project rates", "Kumar Contractors have project prices for RCCBs and 63A MCBs on their Baner site.", "special-rates", [
  ("Item", "The item, with its list price for reference."),
  ("Rate", "This customer's price, which overrides their tier discount."),
  ("Add rate", "Add another item."),
  ("Save rates", "Applies from the next order onwards.")], maxh=100, figw="0.85fr", legw="1fr")

# =============================================================== COLLECTIONS
explainer("Collections", "Module 8", "Collections and payments",
  "Collections shows who owes what and for how long, sorted by the most overdue. Payments are recorded in seconds and matched automatically to the oldest bills. Reminders go to customers on WhatsApp with the amount due and the oldest bill.",
  [("Ageing", "Each customer's dues split into 0–30, 31–60, 61–90 and over 90 days; amounts over 60 days are shown in red."),
   ("Send reminder", "A WhatsApp message to the customer with the outstanding amount and the oldest bill number and age."),
   ("Record payment", "Enter the amount, mode (UPI, NEFT, cheque, cash) and reference such as the UTR or cheque number."),
   ("Oldest bills first", "The receipt clears the oldest invoices first. Any extra is kept as an advance."),
   ("Tally", "Each receipt is queued as a receipt voucher to your bank ledger."),
   ("Receipts today", "lists every receipt recorded today and which bills it cleared.")],
  ["A receipt can never over-pay an invoice", "Retries and double taps never record the same payment twice", "Delivery staff cannot record payments"],
  ["Faster collections and a shorter cash cycle", "No arguments about which bill a payment was for", "Salespeople can collect and record payment on the visit"],
  "Owner, accountant, salespeople", toc_title="Module 8: Collections and payments")
annotated("Collections", "Collections: who owes what, and since when", "Customers with the most overdue money are at the top.", "collections", [
  ("Total receivable", "Everything customers owe, and how many customers."),
  ("Over 60 days", "Money that needs follow-up today."),
  ("Collected today", "Receipts recorded today."),
  ("Ageing columns", "Amounts by age; 61–90 and 90+ are in red."),
  ("A customer", "Shiv Shakti Traders: ₹92,000 owed, part of it over 90 days."),
  ("Send reminder", "WhatsApp reminder with amount and oldest bill."),
  ("Record payment", "Record a receipt for this customer."),
  ("Receipts today", "Each receipt and the bills it was applied to.")], maxh=145, figw="1.4fr")
annotated("Collections", "Recording a payment", "Shiv Shakti Traders pay ₹24,600 by UPI. It clears their 96-day-old bill first.", "payment", [
  ("Amount", "Pre-filled with the amount owed; any amount can be entered."),
  ("Mode", "UPI, NEFT, cheque or cash."),
  ("Reference", "UTR, cheque number or other reference, kept on the receipt and the Tally voucher."),
  ("Save receipt", "Records the receipt, clears the oldest bills and queues the voucher for Tally.")], maxh=100, figw="0.85fr", legw="1fr")

# =============================================================== FIELD
explainer("Field and delivery", "Module 9", "Field force and delivery tracking",
  "Salespeople and drivers use DistributorOS on their phones. While on duty they share their live location, salespeople check in at each shop they visit, and drivers confirm each delivery with a photo. The owner sees who is live, where they are, the route they have taken today and every delivery.",
  [("Share while on duty", "One tap on the phone starts sharing location every minute while the app is open; another tap stops it."),
   ("Team on the move", "Shows each person's last position, whether they are live, and how many points were recorded today."),
   ("Where now / today's route", "Open the current position or today's route in Google Maps."),
   ("Check-in", "A salesperson checks in at a shop with an optional note; location is attached if allowed."),
   ("Salesperson cards", "Beat, visits today, last check-in, sales and collections this month against target."),
   ("Deliveries today", "Every dispatched and delivered order with vehicle, driver, invoice and proof photo."),
   ("Driver alert", "When an order is dispatched, the driver receives the drop list on WhatsApp.")],
  ["Location is shared only while the person chooses, and only while on duty", "Location points older than 30 days are deleted automatically", "Only the owner and accountant can see others' locations"],
  ["Know where the team is without calling", "Visit coverage and productivity are measurable", "Photo proof for every delivery"],
  "Salespeople and delivery staff (share, check in); owner and accountant (view)", toc_title="Module 9: Field force and delivery tracking")
annotated("Field and delivery", "Field and delivery: the owner's view", "Live location, visits and today's deliveries in one place.", "field", [
  ("Team on the move", "Everyone sharing location in the last 12 hours."),
  ("Live", "Position updated in the last five minutes; otherwise minutes since last seen."),
  ("Where now", "Opens the current position in Google Maps."),
  ("Today's route", "Opens today's route in Google Maps."),
  ("Salesperson card", "Beat, visits today, last check-in, sales and collections this month."),
  ("Visits today", "Each check-in with time, shop and note."),
  ("Map", "The location of that check-in."),
  ("Deliveries today", "Vehicle, driver, invoice, customer and status."),
  ("Delivered + photo", "Confirm a delivery here or from the driver's phone, with a photo."),
  ("Proof photo", "The delivery photo taken by the driver.")], maxh=150, figw="1.3fr")
page("Field and delivery", f"""
  <div class="head"><h2>On the salesperson's phone</h2>
  <p class="lede">The same app runs in the phone's browser; nothing to install. A salesperson starts their day by tapping “Share while on duty” and checks in at each shop.</p></div>
  <div class="annot" style="grid-template-columns:0.6fr 1fr">
    <div class="figwrap">{shot('phone-field', 150)}</div>
    {legend([("Share while on duty", "Starts sharing location every minute while the app is open. The phone asks for permission the first time."),
             ("Choose shop", "The customer being visited."),
             ("Check in", "Records the visit with time, optional note and location. It appears on the owner's screen immediately.")])}
  </div>""")

# =============================================================== TALLY
explainer("Tally", "Module 10", "Tally integration",
  "DistributorOS works alongside TallyPrime rather than replacing it, so your accountant and CA keep working the way they do today. Every invoice, receipt and purchase is posted to Tally automatically, and items, stock and customers can be brought in from Tally when you start or at any time.",
  [("Sales invoices", "are posted as sales vouchers: customer debited, sales ledger and CGST/SGST credited."),
   ("Receipts", "are posted as receipt vouchers to your bank ledger with the payment reference."),
   ("Goods receipts", "are posted as purchase vouchers with input CGST/SGST and the supplier invoice number."),
   ("Automatic sync", "Vouchers are posted every minute when Tally is reachable, or on demand with one button."),
   ("Exactly once", "Each voucher is posted once even if two people press sync or the connection drops mid-way; failures are retried and then flagged."),
   ("Pull from Tally", "Brings in stock items, closing stock (optional) and customer ledgers with mobile numbers, matching what already exists."),
   ("Ledger mapping", "Your ledger names for sales, GST, bank and purchases are configured once.")],
  ["A voucher is created in the same step as the invoice or receipt, so none can be missed", "Customers imported from Tally start at a zero credit limit", "Stock pulled from Tally never drops below what is reserved"],
  ["No double entry between systems", "Books stay current for GST filing", "The accountant and CA keep using Tally"],
  "Owner and accountant", toc_title="Module 10: Tally integration")
annotated("Tally", "Tally sync screen", "Three vouchers are waiting; two were posted earlier today.", "tally", [
  ("Push to Tally", "Posts all waiting vouchers now."),
  ("Waiting to post", "Vouchers queued for Tally."),
  ("Posted today", "Vouchers posted today."),
  ("Failed", "Vouchers Tally rejected after retries, with the reason and a retry button."),
  ("Queue", "Each waiting voucher: type, reference, party and amount."),
  ("Recently posted", "Each posted voucher with its Tally voucher number and time."),
  ("Pull from Tally", "Bring in items and customers; shows the result of the last pull."),
  ("Also set stock", "Optionally sets stock to Tally's closing balance in the main godown."),
  ("Pull button", "Runs the pull."),
  ("Ledger mapping", "The Tally ledgers used for sales, GST and bank.")], maxh=150, figw="1.3fr")

# =============================================================== ACCESS
page("Access and team", f"""
  <div class="chap">Module 11</div>
  <div class="head"><h2>Sign-in, new business signup and team management</h2>
  <p class="lede">Each person has their own login. A new distributor can create their business account in a minute (when signup is enabled), and the owner then adds the team and assigns roles.</p></div>
  <div class="annot3">
    <div><div class="figwrap">{shot('login', 72)}</div>{legend([("Email", "Each person signs in with their own email."), ("Password", "Stored securely; repeated wrong attempts are slowed down."), ("Sign in", "Opens the screens for that person's role."), ("Create an account", "For a new business, when signup is enabled.")])}</div>
    <div><div class="figwrap">{shot('signup', 72)}</div>{legend([("Business name", "Your trading name."), ("GSTIN", "Optional at signup."), ("Your name", "The owner's name."), ("Email", "The owner's login."), ("Create account", "Creates the business with a main godown and default price tiers.")])}</div>
  </div>""", toc_title="Module 11: Sign-in, signup and team")
annotated("Access and team", "Team: who can sign in", "The owner adds people, assigns their role and removes access when someone leaves.", "team", [
  ("Add person", "Name, email, temporary password, role, and for salespeople a monthly target and beat."),
  ("Role", "Owner, accountant, salesperson or delivery."),
  ("Monthly target", "Used on the dashboard and field screens."),
  ("Status", "Active, or removed."),
  ("Remove access", "Stops the person signing in immediately; their history stays.")], maxh=100, figw="1.7fr")

page("Mobile", f"""
  <div class="chap">Module 12</div>
  <div class="head"><h2>Works on any phone</h2>
  <p class="lede">DistributorOS runs in the phone's browser with screens designed for small displays, so there is nothing to install or update. Owners approve and watch the numbers, salespeople book orders and check in, and drivers confirm deliveries with the phone camera.</p></div>
  <div class="phones">
    <figure class="frame phone"><img src="{img('phone-dashboard')}"><figcaption>Owner: dashboard</figcaption></figure>
    <figure class="frame phone"><img src="{img('phone-inbox')}"><figcaption>Office: WhatsApp orders</figcaption></figure>
    <figure class="frame phone"><img src="{img('phone-field')}"><figcaption>Salesperson: field</figcaption></figure>
  </div>""", toc_title="Module 12: Mobile")

# =============================================================== MORE WORKFLOWS
def chain(items, y=20, w=140, gap=24, x0=20):
    out = []
    for i, (t, sub, *k) in enumerate(items):
        x = x0 + i * (w + gap)
        out.append(node(x, y, w, 58, t, sub, k[0] if k else ""))
        if i: out.append(arrow(x - gap, y + 29, x - 4, y + 29))
    return out
proc = chain([("Low stock", "free + on order < reorder", "src"), ("Purchase order", "supplier, godown, rates"), ("Sent", "WhatsApp to supplier"),
              ("Goods receipt", "full or partial"), ("Stock in", "free to sell"), ("Tally", "purchase voucher", "tally")])
fefo = chain([("Order line", "50 strips paracetamol", "src"), ("Check licence", "if prescription item", "gate"), ("Skip expired", "never sold", "gate"),
              ("Earliest first", "oldest valid batch"), ("Reserve", "batches recorded"), ("Dispatch", "those batches leave")])
tal = chain([("Invoice / receipt / GRN", "created in DistributorOS", "src"), ("Queued", "same step, can't be missed"), ("Sync", "every minute or on demand"),
             ("TallyPrime", "voucher created", "tally"), ("Posted", "Tally number saved")], w=158, gap=30)
page("Workflow", f"""
  <div class="chap">More workflows</div>
  <div class="head"><h2>Purchasing, pharma orders and Tally posting</h2>
  <p class="lede">Three supporting flows, each running automatically once set up.</p></div>
  <h4 class="dl">Procure to stock</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(proc)}</svg>
  <p class="note">Reorder suggestions consider what is already on order, so the same item isn't ordered twice. Goods received are free to sell as soon as the receipt is saved.</p>
  <h4 class="dl">Pharma order: licence and first expiry, first out</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(fefo)}</svg>
  <p class="note">If the customer's licence is missing or expired, prescription lines are refused with the reason. Over-the-counter items continue normally.</p>
  <h4 class="dl">Every voucher reaches Tally exactly once</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(tal)}</svg>
  <p class="note">If Tally is closed or unreachable, vouchers wait in the queue and are posted when it comes back. Rejected vouchers are shown with Tally's reason and can be retried.</p>""",
     toc_title="Purchasing, pharma and Tally flows")

# =============================================================== TECH / SECURITY
page("Technology", """
  <div class="chap">Technology and security</div>
  <div class="head"><h2>Integrations, hosting and data protection</h2>
  <p class="lede">DistributorOS runs on Microsoft Azure in an Indian region. Your data stays in India, is backed up daily and is protected at every layer.</p></div>
  <div class="grid3">
    <div class="box"><h3>Integrations</h3><ul>
      <li><b>WhatsApp Business Platform</b> (Meta Cloud API): messages, voice notes and photos in; confirmations, reminders, driver alerts and purchase orders out. Approved message templates are used for messages outside WhatsApp's 24-hour window.</li>
      <li><b>TallyPrime</b>: sales, receipt and purchase vouchers out; items, stock and customers in.</li>
      <li><b>Speech recognition</b> (Azure AI): voice notes in Hindi, Marathi or English.</li>
      <li><b>Text recognition</b> (Azure AI): photos of handwritten order lists.</li>
      <li><b>Google Maps</b>: locations and routes.</li>
    </ul></div>
    <div class="box"><h3>Hosting and reliability</h3><ul>
      <li>Hosted on Microsoft Azure, Central India region</li>
      <li>Managed PostgreSQL database with 14 days of automatic backups</li>
      <li>Photos and voice notes stored in Azure Blob Storage with 14-day deleted-file recovery</li>
      <li>Scales automatically with the number of users</li>
      <li>Updates are tested automatically before release and rolled out without downtime</li>
    </ul></div>
    <div class="box"><h3>Security and privacy</h3><ul>
      <li>Each business's data is kept separate; every request is checked against the signed-in business</li>
      <li>Role permissions enforced on the server for every action</li>
      <li>Passwords stored as one-way hashes; repeated failed logins are slowed down</li>
      <li>All traffic encrypted (HTTPS); WhatsApp messages verified as genuinely from Meta</li>
      <li>Owner overrides, credit changes and stock adjustments are logged with name and time</li>
    </ul></div>
  </div>
  <div class="box wide quality"><h3>Tested for busy days</h3>
    <p>The system was load-tested with 50 people working at the same moment on each critical action. In every test, stock was never sold twice, invoice numbers were never duplicated or skipped, payments were never counted twice, expired batches were never sold, and stock transfers never lost a unit. Every screen is tested on desktop and on phone.</p></div>""",
     toc_title="Integrations, hosting and security")

# =============================================================== IMPLEMENTATION
phases = [("Week 1", "Setup", "Business account, godowns, team and roles; WhatsApp Business number connected; Tally connection configured."),
          ("Week 1–2", "Data", "Items, customers and opening stock pulled from Tally or loaded from Excel; price tiers, special rates and credit limits set; how retailers write each item taught to the system."),
          ("Week 2", "Training", "Owner, office, salespeople and drivers trained on their own screens (about one hour each)."),
          ("Week 3–4", "Pilot", "Live use alongside the current process; WhatsApp message templates approved by Meta; daily check-ins."),
          ("Week 5", "Go live", "Full switch-over; Tally auto-sync on; ongoing support.")]
ph = "".join(f'<div class="phase"><span class="wk">{E(a)}</span><b>{E(b)}</b><p>{E(c)}</p></div>' for a, b, c in phases)
page("Getting started", f"""
  <div class="chap">Getting started</div>
  <div class="head"><h2>Implementation plan</h2>
  <p class="lede">A typical distributor is live in about five weeks. Most of the effort is in getting items and customers right at the start, which we do with you.</p></div>
  <div class="phases">{ph}</div>
  <div class="two">
    <div class="box"><h3>What we need from you</h3><ol>
      <li>Your item list, or access to Tally to pull it</li>
      <li>Customer list with WhatsApp numbers, price tier and credit limit</li>
      <li>Godowns, vehicles with driver numbers, and team members with roles</li>
      <li>Tally company and ledger names, and a way for the system to reach your Tally computer (a small connector or VPN set up by us)</li>
      <li>A WhatsApp Business number to connect (a new or existing number)</li>
      <li>For pharma: which items are batch-tracked and which need a licence, and customers' drug licences</li>
    </ol></div>
    <div class="box"><h3>What we provide</h3><ol>
      <li>Hosting, backups and security on Microsoft Azure</li>
      <li>WhatsApp Business Platform setup and message template approval</li>
      <li>Data loading and item-matching setup</li>
      <li>Training for every role</li>
      <li>Pilot support with daily check-ins</li>
      <li>Ongoing support and updates</li>
    </ol></div>
  </div>""", toc_title="Implementation plan")

page("Next steps", """
  <div class="closing">
    <div class="brand"><span class="logo">D</span>DistributorOS</div>
    <h2>Next steps</h2>
    <ol class="next">
      <li><b>Live walkthrough</b> of the screens in this document on your own laptop and phone.</li>
      <li><b>Pilot scope</b>: agree the godowns, team members and product categories for the pilot.</li>
      <li><b>Data</b>: share your item and customer lists, or give us access to pull them from Tally.</li>
      <li><b>WhatsApp</b>: choose the business number to connect.</li>
      <li><b>Start</b>: we set up your account and begin the five-week plan.</li>
    </ol>
    <p class="fine">Screens in this document show sample data for two example businesses (an electricals distributor and a pharma distributor). Names, numbers and amounts are illustrative.</p>
  </div>""", toc_title="Next steps")

# =============================================================== CSS + RENDER
CSS = """
@page { size: A4 landscape; margin: 0; }
:root { --ink:#121820; --ink2:#46505e; --muted:#7a8494; --line:#e1e5eb; --bg:#f3f5f8; --accent:#256abf; --soft:#e7effa; --good:#0a7d0a; --bad:#c23232; --warn:#9a6400; }
* { box-sizing: border-box; }
html, body { margin:0; font-family: "Inter", system-ui, sans-serif; color: var(--ink); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 297mm; height: 210mm; padding: 13mm 15mm 12mm; position: relative; page-break-after: always; overflow: hidden; display: flex; flex-direction: column; gap: 4.5mm; background:#fff; }
.page:last-child { page-break-after: auto; }
.runner { position:absolute; top:5.5mm; left:15mm; right:15mm; display:flex; justify-content:space-between; font-size:7.3pt; color:var(--muted); letter-spacing:.06em; text-transform:uppercase; font-weight:600; }
.runner .b { color: var(--accent); }
.foot { position:absolute; bottom:5mm; left:15mm; right:15mm; display:flex; justify-content:space-between; font-size:7.3pt; color:var(--muted); }
h1,h2,h3,h4 { margin:0; font-family: "Inter Display","Inter",sans-serif; text-wrap: balance; }
h2 { font-size: 18pt; font-weight: 650; letter-spacing:-.01em; }
h3 { font-size: 10.5pt; font-weight: 650; margin-bottom: 2mm; }
h4 { font-size: 8pt; text-transform: uppercase; letter-spacing: .07em; color: var(--muted); font-weight: 650; margin-bottom: 2mm; }
.chap { font-size: 8pt; font-weight:700; color: var(--accent); text-transform: uppercase; letter-spacing:.08em; margin-bottom:-2mm; }
.head { display:flex; flex-direction:column; gap:1.5mm; }
.lede { margin:0; font-size: 10.3pt; color: var(--ink2); line-height:1.45; max-width: 240mm; }
/* annotated screenshot */
.annot { display:grid; gap: 7mm; flex:1; min-height:0; align-items:start; }
.figwrap { display:flex; justify-content:center; }
.shot { position: relative; display:inline-block; border:1px solid var(--line); border-radius: 2.5mm; box-shadow: 0 1.5mm 5mm rgba(18,24,32,.10); background:#fff; }
.shot img { display:block; max-width:100%; width:auto; height:auto; border-radius: 2.5mm; }
.mk { position:absolute; transform: translate(-50%,-50%); width: 5.4mm; height: 5.4mm; border-radius: 50%; background: #e2571e; color:#fff; font: 700 7.5pt Inter, sans-serif; display:grid; place-items:center; box-shadow: 0 0 0 0.6mm #fff, 0 0.6mm 1.5mm rgba(0,0,0,.35); }
ol.legend { list-style:none; margin:0; padding:0; display:grid; gap: 2.1mm; font-size: 8.6pt; line-height: 1.38; color: var(--ink2); }
ol.legend.cols3 { grid-template-columns: repeat(3, 1fr); column-gap: 7mm; }
ol.legend li { display:grid; grid-template-columns: 6mm 1fr; gap: 2.2mm; align-items:start; }
ol.legend .num { width: 5mm; height: 5mm; border-radius: 50%; background: #e2571e; color:#fff; font-weight:700; font-size: 7.3pt; display:grid; place-items:center; margin-top: .3mm; }
ol.legend b { color: var(--ink); font-weight: 600; margin-right: 1.2mm; }
.annot3 { display:grid; grid-template-columns: 1fr 1fr; gap: 10mm; }
.annot3 > div { display:grid; grid-template-columns: auto 1fr; gap: 6mm; align-items:start; }
/* explainer */
.explain { display:grid; grid-template-columns: 1.25fr 1fr; gap: 9mm; flex:1; min-height:0; }
.explain .box { font-size: 9.8pt; } .explain .box ul { gap: 2.2mm; }
ol.steps-list { margin:0; padding:0; list-style:none; counter-reset: s; display:grid; gap: 3.6mm; font-size: 10.2pt; line-height: 1.45; color: var(--ink2); }
ol.steps-list li { counter-increment: s; display:grid; grid-template-columns: 7mm 1fr; }
ol.steps-list li::before { content: counter(s); width: 5.6mm; height: 5.6mm; border-radius: 50%; background: var(--soft); color: var(--accent); font-weight:700; font-size: 8pt; display:grid; place-items:center; }
ol.steps-list b { color: var(--ink); font-weight: 600; }
.side { display:flex; flex-direction:column; gap: 4mm; }
.box { border:1px solid var(--line); border-radius: 3mm; padding: 4.5mm 5.5mm; background:#fff; font-size: 9pt; line-height:1.45; color: var(--ink2); }
.box ul, .box ol { margin:0; padding-left: 4.5mm; display:grid; gap: 1.5mm; }
.box b { color: var(--ink); font-weight:600; }
.box p { margin:0; }
.box.rules { background:#fdf8ec; border-color:#efdfb4; } .box.rules h3 { color: var(--warn); }
.box.benefits { background:#eef5ee; border-color:#d3e8d3; } .box.benefits h3 { color: var(--good); }
.box.quality { background: var(--soft); border-color:#cddcf2; }
.users { font-size: 9pt; color: var(--ink2); } .users b { color: var(--ink); }
.two { display:grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
.grid3 { display:grid; grid-template-columns: repeat(3,1fr); gap: 5mm; }
.pillars { display:grid; grid-template-columns: repeat(8,1fr); gap: 3mm; }
.pillars div { border-top: 3px solid var(--accent); padding-top: 2.5mm; font-size: 8.3pt; }
.pillars b { display:block; font-weight:650; margin-bottom: 1mm; }
.pillars span { color: var(--muted); }
table { border-collapse: collapse; width:100%; font-size: 9pt; }
.ps th { text-align:left; font-size: 8pt; text-transform: uppercase; letter-spacing:.06em; color: var(--muted); padding: 2mm 3mm; border-bottom: 1.5px solid var(--ink); }
.ps td { padding: 2.6mm 3mm; border-bottom:1px solid var(--line); vertical-align: top; line-height: 1.4; color: var(--ink2); }
.ps td:first-child { color: var(--bad); width: 30%; } .ps td:nth-child(2) { color: var(--ink); width: 42%; } .ps td:last-child { color: var(--good); font-weight: 500; }
.roles4 { display:grid; grid-template-columns: repeat(4,1fr); gap: 4mm; font-size: 8.6pt; color: var(--ink2); line-height: 1.4; }
.roles4 div { background: var(--bg); border-radius: 2.5mm; padding: 3mm 4mm; } .roles4 b { display:block; color: var(--ink); margin-bottom: 1mm; }
.roles th, .roles td { border-bottom:1px solid var(--line); padding: 1.7mm 3mm; text-align:center; }
.roles thead th { font-size: 8pt; text-transform: uppercase; letter-spacing:.06em; color: var(--muted); }
.roles tbody th { text-align:left; font-weight:500; }
.roles td.yes { color: var(--good); font-weight:700; } .roles td.no { color:#b8bfca; } .roles td.part { color: var(--warn); font-size: 8.2pt; }
.diagram { width:100%; height:auto; }
.diagram .n rect { fill:#fff; stroke:#c9d2de; stroke-width:1.2; }
.diagram .n.src rect { fill: var(--soft); stroke:#9fbde6; }
.diagram .n.gate rect { fill:#fdf2d8; stroke:#e6c374; }
.diagram .n.tally rect { fill:#e4f4e4; stroke:#9ccf9c; }
.diagram .t { font: 600 13px Inter, sans-serif; fill: var(--ink); text-anchor: middle; }
.diagram .t.w, .diagram .s.w { fill:#fff; }
.diagram .s { font: 11px Inter, sans-serif; fill: var(--muted); text-anchor: middle; }
.diagram .a { stroke:#5b6675; stroke-width:1.4; }
.diagram .a.dash { stroke-dasharray: 3 3; }
.diagram .al { font: 11px Inter, sans-serif; fill: var(--warn); }
.diagram.map { max-height: 105mm; }
.mini3 { display:grid; grid-template-columns: repeat(3,1fr); gap: 6mm; font-size: 9pt; color: var(--ink2); line-height:1.4; }
.mini3 b { display:block; color: var(--ink); }
ol.flowsteps { margin:0; padding-left: 5mm; columns: 2; column-gap: 10mm; font-size: 9pt; line-height:1.45; color: var(--ink2); }
ol.flowsteps li { break-inside: avoid; margin-bottom: 2mm; } ol.flowsteps b { color: var(--ink); }
.dl { margin-top: 1mm; }
.note { font-size: 9pt; color: var(--ink2); margin: -1mm 0 1mm; max-width: 240mm; }
.phones { display:grid; grid-template-columns: repeat(3, 1fr); gap: 10mm; flex:1; min-height:0; padding: 0 20mm; }
.frame { margin:0; border:1px solid var(--line); border-radius: 5mm; overflow:hidden; background:#fff; box-shadow: 0 1.5mm 5mm rgba(18,24,32,.08); display:flex; flex-direction:column; height: 140mm; }
.frame img { flex:1; min-height:0; width:100%; object-fit: cover; object-position: top; }
figcaption { font-size: 8.5pt; text-align:center; padding: 2mm; color: var(--ink2); border-top:1px solid var(--line); }
.phases { display:grid; grid-template-columns: repeat(5,1fr); gap: 3mm; }
.phase { border-top: 3px solid var(--accent); padding-top: 2.5mm; font-size: 8.6pt; color: var(--ink2); line-height:1.4; }
.phase .wk { font-size: 7.5pt; font-weight:700; color: var(--accent); text-transform: uppercase; letter-spacing:.05em; }
.phase b { display:block; color: var(--ink); font-size: 10pt; margin: .5mm 0 1mm; } .phase p { margin:0; }
/* toc */
.toc { columns: 2; column-gap: 14mm; font-size: 10pt; margin-top: 4mm; }
.toc div { display:flex; gap: 2mm; align-items: baseline; break-inside: avoid; padding: 1.7mm 0; border-bottom: 1px dotted #cfd6df; }
.toc span.t { flex:1; } .toc span.p { color: var(--accent); font-weight: 600; font-variant-numeric: tabular-nums; }
/* cover + closing */
.cover-page { padding:0; }
.cover { display:grid; grid-template-columns: 1.05fr 1fr; height:100%; }
.cover-text { padding: 26mm 0 18mm 20mm; display:flex; flex-direction:column; gap: 6mm; }
.brand { display:flex; align-items:center; gap:3mm; font-weight:700; font-size: 13pt; }
.logo { width:9mm; height:9mm; border-radius: 2mm; background: var(--accent); color:#fff; display:grid; place-items:center; font-size: 12pt; }
.cover h1 { font-size: 32pt; line-height:1.08; font-weight:700; letter-spacing:-.02em; margin-top: 14mm; max-width: 140mm; }
.cover .sub { font-size: 13pt; color: var(--ink2); margin:0; }
.cover .tags { font-size: 10pt; color: var(--accent); font-weight:600; margin:0; max-width: 130mm; }
.cover-meta { margin-top:auto; display:flex; gap: 8mm; font-size: 8.5pt; color: var(--muted); }
.cover-art { background: linear-gradient(160deg, #e7effa, #cfdff5); position:relative; overflow:hidden; }
.cover-art img { position:absolute; border-radius: 3mm; box-shadow: 0 4mm 12mm rgba(18,40,80,.25); border:1px solid #c9d6ea; }
.cover-art .c1 { width: 190mm; left: 18mm; top: 26mm; }
.cover-art .c2 { width: 52mm; left: 12mm; top: 92mm; border-radius: 5mm; }
.closing { display:flex; flex-direction:column; gap: 6mm; padding: 14mm 30mm; }
.closing h2 { font-size: 26pt; }
ol.next { font-size: 11.5pt; line-height: 1.5; color: var(--ink2); display:grid; gap: 3mm; padding-left: 6mm; margin:0; }
ol.next b { color: var(--ink); }
.fine { font-size: 8.5pt; color: var(--muted); margin-top: 8mm; max-width: 200mm; }
"""
# build TOC
toc_html = '<div class="chap">Contents</div><div class="head"><h2>What this document covers</h2><p class="lede">An introduction to the problems DistributorOS solves, the end-to-end workflow, a detailed explanation of each module with annotated screens, and how we get you started.</p></div><div class="toc">' + \
    "".join(f'<div><span class="t">{E(t)}</span><span class="p">{p}</span></div>' for t, p in toc) + "</div>"
out = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>DistributorOS product walkthrough</title><style>', CSS, "</style></head><body>"]
n = len(pages)
for i, (section, body, cls) in enumerate(pages, 1):
    body = body.replace("<!--TOC-->", toc_html)
    run = "" if cls == "cover-page" else f'<div class="runner"><span class="b">DistributorOS</span><span>{E(section)}</span></div><div class="foot"><span>Product walkthrough · Screens show sample data</span><span>{i} / {n}</span></div>'
    out.append(f'<section class="page {cls}">{run}{body}</section>')
out.append("</body></html>")
pathlib.Path("/home/claude/demo-pdf/guide2.html").write_text("".join(out))
print(n, "pages")
