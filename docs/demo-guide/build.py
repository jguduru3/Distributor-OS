"""Builds the DistributorOS client demo guide (HTML -> PDF via Chromium)."""
import html, pathlib

SH = pathlib.Path("/home/claude/demo-pdf/shots")
def img(name): return f"file://{SH / name}.png"
E = html.escape

pages = []
def page(section, body, cls=""):
    pages.append((section, body, cls))

def screen(section, title, lede, shot, points, aside_extra="", fit="top", tall=False):
    pts = "".join(f"<li><b>{E(a)}</b> {E(b)}</li>" for a, b in points)
    page(section, f"""
      <div class="head"><h2>{E(title)}</h2><p class="lede">{E(lede)}</p></div>
      <div class="screen-row">
        <figure class="frame{' tall' if tall else ''}"><img src="{img(shot)}" style="object-position:{fit}"></figure>
        <aside><h4>What to show</h4><ul class="points">{pts}</ul>{aside_extra}</aside>
      </div>""")

def pair(section, title, lede, a, b, points, wa="1.55fr", wb="1fr", ha=None):
    pts = "".join(f"<li><b>{E(x)}</b> {E(y)}</li>" for x, y in points)
    page(section, f"""
      <div class="head"><h2>{E(title)}</h2><p class="lede">{E(lede)}</p></div>
      <div class="pair" style="grid-template-columns:{wa} {wb}">
        <figure class="frame"><img src="{img(a)}"></figure>
        <figure class="frame modal-shot"><img src="{img(b)}"></figure>
      </div>
      <ul class="points cols">{pts}</ul>""")

# ---------------------------------------------------------------- cover
page("", f"""
  <div class="cover">
    <div class="cover-text">
      <div class="brand"><span class="logo">D</span>DistributorOS</div>
      <h1>The operating system for wholesale distribution</h1>
      <p class="sub">Product demo guide: features, screens and workflows</p>
      <p class="tags">FMCG · Electricals · Pharma · Building materials</p>
      <div class="cover-meta"><span>November 2026</span><span>Prepared by Truerenewables</span><span>Demo data is fictional</span></div>
    </div>
    <div class="cover-art">
      <img class="c1" src="{img('dashboard')}"><img class="c2" src="{img('phone-inbox')}">
    </div>
  </div>""", "cover-page")

# ---------------------------------------------------------------- problem / solution
page("Overview", """
  <div class="head"><h2>One system from WhatsApp order to Tally entry</h2>
  <p class="lede">Distributors take orders on WhatsApp, calls and through salespeople, while stock, credit and payments live in Tally and in people's heads. DistributorOS connects them so every order is checked against stock and credit before it is promised, and every rupee lands in Tally without retyping.</p></div>
  <div class="two">
    <div class="box problem"><h3>Today</h3><ul>
      <li>Orders arrive as WhatsApp texts, voice notes and photos of handwritten lists, then get retyped into Tally</li>
      <li>Stock promised to one retailer is sold to another; shortages surface at packing</li>
      <li>Orders are accepted from customers already over their limit or with 90-day-old bills</li>
      <li>Collections depend on memory; no ageing view on the phone</li>
      <li>No view of where salespeople and vans are, or what was delivered</li>
    </ul></div>
    <div class="box solution"><h3>With DistributorOS</h3><ul>
      <li>Messages are read automatically and turned into priced draft orders in seconds</li>
      <li>Stock is reserved at confirmation, per godown, first-expiry-first-out for batch items</li>
      <li>Credit limits, overdue bills and drug licences are checked before confirmation</li>
      <li>Receipts clear the oldest bills first; reminders go out on WhatsApp</li>
      <li>Live location, check-ins, delivery photos, and two-way Tally sync</li>
    </ul></div>
  </div>
  <div class="pillars">
    <div><b>WhatsApp order capture</b><span>Text, voice notes, photos</span></div>
    <div><b>Live inventory</b><span>Godowns, reservation, batches</span></div>
    <div><b>Pricing and credit</b><span>Tiers, special rates, limits</span></div>
    <div><b>Collections</b><span>Ageing, receipts, reminders</span></div>
    <div><b>Field and delivery</b><span>GPS, check-ins, proof of delivery</span></div>
    <div><b>Purchases</b><span>Reorder, PO, goods receipt</span></div>
    <div><b>Tally integration</b><span>Vouchers out, masters in</span></div>
  </div>""")

# ---------------------------------------------------------------- workflow diagram: order to cash
def node(x, y, w, h, title, sub="", kind=""):
    return f"""<g class="n {kind}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>
      <text x="{x+w/2}" y="{y+h/2-(6 if sub else -5)}" class="t">{E(title)}</text>
      {f'<text x="{x+w/2}" y="{y+h/2+14}" class="s">{E(sub)}</text>' if sub else ''}</g>"""
def arrow(x1, y1, x2, y2, label="", lx=None, ly=None):
    lab = f'<text x="{lx if lx is not None else (x1+x2)/2}" y="{ly if ly is not None else (y1+y2)/2-6}" class="al">{E(label)}</text>' if label else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="a" marker-end="url(#ah)"/>{lab}'

DEFS = '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5b6675"/></marker></defs>'
W, Hn = 150, 58
row1 = [("WhatsApp message", "text · voice · photo", "src"), ("Draft order", "items matched, priced"), ("Checks", "stock · credit · licence", "gate"),
        ("Confirmed", "stock held, reply sent"), ("Packed", "")]
row2 = [("Dispatched", "invoice + driver alert"), ("Delivered", "photo proof"), ("Payment", "oldest bills first"), ("Tally", "sales + receipt vouchers", "tally")]
svg = [DEFS]
xs1 = [20 + i * 190 for i in range(5)]
for (t, s, *k), x in zip(row1, xs1): svg.append(node(x, 30, W, Hn, t, s, k[0] if k else ""))
for i in range(4): svg.append(arrow(xs1[i] + W, 59, xs1[i + 1] - 4, 59))
xs2 = [xs1[4] - i * 190 - 95 for i in range(4)]
for (t, s, *k), x in zip(row2, xs2): svg.append(node(x, 170, W, Hn, t, s, k[0] if k else ""))
svg.append(f'<path d="M{xs1[4]+W/2},88 V128 H{xs2[0]+W/2} V166" class="a" fill="none" marker-end="url(#ah)"/>')
for i in range(3): svg.append(arrow(xs2[i], 199, xs2[i + 1] + W + 4, 199))
# hold branch
svg.append(node(xs1[2], 292 - 60, W, 46, "Credit hold", "owner approves or asks for payment", "hold") if False else "")
svg.append(f'<path d="M{xs1[2]+W/2},88 V110" class="a dash" fill="none"/><text x="{xs1[2]+W/2+8}" y="104" class="al l">fails → hold, back-order or block</text>')
flow1 = f'<svg viewBox="0 0 980 250" class="diagram">{"".join(svg)}</svg>'

page("Workflow", f"""
  <div class="head"><h2>Order to cash, end to end</h2>
  <p class="lede">The main demo story. Every step updates the dashboard, and money movements are queued for Tally in the same database transaction, so nothing is posted twice or lost.</p></div>
  {flow1}
  <div class="steps">
    <div><b>1 · Capture</b>Retailer sends “1.5 wire - 20 coil, 32A MCB 100 pcs” or a voice note. Each line is matched to an item and priced at that customer's tier or special rate.</div>
    <div><b>2 · Check</b>Free stock in the chosen godown, credit limit after this order, oldest unpaid bill, drug licence for prescription items.</div>
    <div><b>3 · Confirm</b>Stock is reserved, shortfall becomes back-order, and a confirmation goes back on WhatsApp automatically.</div>
    <div><b>4 · Fulfil</b>Pack, dispatch with a vehicle (invoice raised, driver gets the drop list), deliver with a photo.</div>
    <div><b>5 · Collect and post</b>Receipts clear oldest bills first. Sales, receipts and purchases post to TallyPrime.</div>
  </div>""")

# ---------------------------------------------------------------- roles
R = [("Dashboard", 1, 1, 1, 0), ("WhatsApp orders", 1, 1, "Own customers", 0), ("Confirm orders, credit override", "Override", 1, "No override", 0),
     ("Sales orders: book", 1, 1, 1, 0), ("Pack, dispatch, deliver", 1, 1, 0, 1), ("Inventory: view", 1, 1, 1, 0),
     ("Stock adjust, transfers", 1, 1, 0, 0), ("Items, godowns", 1, 0, 0, 0), ("Customers: credit, rates, licences", 1, 1, "View", 0),
     ("Purchases and goods receipt", 1, 1, 0, 0), ("Collections, receipts, reminders", 1, 1, 1, 0), ("Field: check-in, live location", "View all", "View all", "Share", "Share"),
     ("Tally sync and pull", 1, 1, 0, 0), ("Team and access", 1, 0, 0, 0)]
def cell(v):
    if v == 1: return '<td class="yes">✓</td>'
    if v == 0: return '<td class="no">–</td>'
    return f'<td class="part">{E(v)}</td>'
rows = "".join(f"<tr><th>{E(r[0])}</th>{''.join(cell(v) for v in r[1:])}</tr>" for r in R)
page("Access", f"""
  <div class="head"><h2>Roles: everyone sees only their part</h2>
  <p class="lede">Four roles, enforced on the server for every request. Each business is a separate tenant; one business can never see another's data.</p></div>
  <table class="roles"><thead><tr><th></th><th>Owner</th><th>Accountant</th><th>Salesperson</th><th>Delivery</th></tr></thead><tbody>{rows}</tbody></table>""")

# ---------------------------------------------------------------- screens
screen("Screens · Dashboard", "Dashboard: the owner's morning view",
       "Sales, open orders, receivables and stock risks in one screen, updated live from every order, payment and dispatch.",
       "dashboard", [("Sales today", "against the same day last week; 30-day trend with today live."),
                     ("Receivables", "total and the share over 30 days, with an ageing chart."),
                     ("Credit used vs limit", "the five customers closest to their limit."),
                     ("Order sources", "how much business comes through WhatsApp vs salespeople vs phone."),
                     ("Salespeople", "month-to-date sales against target, and the activity feed.")], tall=True)

screen("Screens · WhatsApp orders", "WhatsApp orders: a message becomes a priced order",
       "Each incoming message is read, matched to the item master and turned into a draft with live stock and credit, ready to confirm in one tap.",
       "inbox", [("Item matching", "“1.5 wire - 20 coil” becomes FR House Wire 1.5 sq mm × 20, with the original words shown underneath."),
                 ("Customer pricing", "Tier A −8% applied automatically; project rates override it."),
                 ("Live stock", "free quantity per line; short lines become back-orders."),
                 ("Credit box", "limit, outstanding, position after this order, oldest bill."),
                 ("Confirm & reply", "reserves stock and sends the confirmation on WhatsApp.")])

screen("Screens · WhatsApp orders", "Credit hold: the order waits for the owner",
       "Shiv Shakti Traders would go over their ₹1 lakh limit with bills 96 days old. The order cannot be confirmed until the owner decides.",
       "inbox-hold", [("Hold, not reject", "the draft stays ready; nothing is reserved yet."),
                      ("Approve override", "owner only; logged in the activity feed with their name."),
                      ("Ask for payment first", "sends a WhatsApp reminder with the amount due and the oldest bill."),
                      ("Not an order", "clears chatter from the inbox.")])

screen("Screens · WhatsApp orders", "Voice notes, photos and items the system doesn't know",
       "Voice notes are transcribed and photos of handwritten lists are read (Azure AI Speech and Vision), then parsed like any text order.",
       "inbox-voice", [("Play voice note", "the original audio stays attached to the message."),
                       ("Transcribe / Read text", "re-runs reading if the first attempt failed."),
                       ("Not matched", "“changeover switch 63A x 2” must be picked from the item list or skipped before confirming."),
                       ("Teach the system", "add how retailers write an item as match patterns on the item.")])

pair("Screens · Sales orders", "Sales orders: pipeline and orders from the field",
     "Every order moves Confirmed → Packed → Out for delivery → Delivered. Salespeople and phone orders are booked here with the same stock and credit rules.",
     "orders", "new-order",
     [("Pipeline", "count and value at each stage; delivered shows today only."),
      ("Dispatch & invoice", "choose the vehicle; invoice is raised and queued for Tally, driver gets the drop list on WhatsApp."),
      ("Proof of delivery", "photo stored in Azure Blob Storage, viewable from the order."),
      ("New order", "customer, ship-from godown, items; owner can pre-approve a credit override.")])

pair("Screens · Inventory", "Inventory: free stock across godowns",
     "Stock is held per item per godown. Free stock is on hand minus what open orders have reserved, so salespeople never promise stock that is already sold.",
     "inventory", "transfer",
     [("Godown filter", "all godowns combined, or one at a time."),
      ("Cover vs reorder", "items below reorder level sort to the top."),
      ("Transfer stock", "moves free stock between godowns; reserved stock can't be moved."),
      ("Adjust and edit", "goods received, count corrections, damage; owner manages items and match patterns.")])

pair("Screens · Pharma", "Batches and expiry (pharma demo business)",
     "For medicines, every batch is tracked with its expiry. Orders always take the batch that expires first and never touch expired stock.",
     "pharma-inventory", "pharma-batches",
     [("Next expiry", "per item, with expired quantity flagged in red."),
      ("Expiring report", "expired and next-90-day stock with its value, to return or liquidate in time."),
      ("Stock detail", "each batch by godown, including the 2–8 °C cold room."),
      ("First expiry, first out", "PC24A11 is expired and skipped; PC25B07 is used before PC25D19.")])

screen("Screens · Pharma", "Drug licence check on prescription items",
       "Lifeline Chemists' drug licence expired on 14 Nov. Azithromycin is a prescription item, so the order is blocked with the reason shown.",
       "pharma-licence", [("Per item", "items marked “buyer needs a valid drug licence” are checked; OTC items are not."),
                          ("Per customer", "licence number and validity date on the customer record."),
                          ("Enforced on the server", "the API refuses the order even if the screen is bypassed."),
                          ("Fix", "renew the licence date under Customers → Details and confirm.")])

pair("Screens · Purchases", "Purchases: reorder, order, receive",
     "Low-stock items are suggested with quantities. Purchase orders go to suppliers on WhatsApp; goods receipts add stock and post a purchase voucher to Tally.",
     "purchases", "grn",
     [("Reorder suggestions", "below reorder level after counting what's already on order."),
      ("Send to supplier", "PO text or approved template on WhatsApp."),
      ("Goods receipt", "full or partial; can't receive more than ordered."),
      ("Batch items", "batch number and expiry are required at receipt (see the insulin receipt in the pharma demo).")])

pair("Screens · Customers", "Customers: pricing, credit and licences",
     "Each customer has a price tier, optional special rates, a credit limit and, for pharma, a drug licence. These apply automatically to every order.",
     "customers", "special-rates",
     [("Used vs limit", "outstanding bills plus open orders against the limit."),
      ("Status", "Good, Watch (near limit or bills over 60 days) or Hold."),
      ("Special rates", "project prices that override the tier discount for one customer."),
      ("Details", "town, GSTIN, salesperson, drug licence and validity.")], wa="1.7fr", wb="0.9fr")

pair("Screens · Collections", "Collections: who owes what, and since when",
     "Ageing by customer with overdue amounts in red. Receipts clear the oldest bills first and are queued for Tally.",
     "collections", "payment",
     [("Ageing buckets", "0–30, 31–60, 61–90 and 90+ days, sorted by overdue amount."),
      ("Send reminder", "amount due and oldest bill on WhatsApp (approved template outside the 24-hour window)."),
      ("Record payment", "UPI, NEFT, cheque or cash with reference; extra becomes advance."),
      ("Safe on bad networks", "a double tap or retry records the receipt once.")])

page("Screens · Field and delivery", f"""
  <div class="head"><h2>Field and delivery: where the team is and what was delivered</h2>
  <p class="lede">Salespeople and drivers share live location while on duty and check in at shops. The owner sees who is live, today's route and every delivery with photo proof.</p></div>
  <div class="pair" style="grid-template-columns:1.75fr 0.55fr">
    <figure class="frame"><img src="{img('field')}" style="object-position:top"></figure>
    <figure class="frame phone"><img src="{img('phone-field')}"></figure>
  </div>
  <ul class="points cols">
    <li><b>Team on the move</b> live / last-seen status, “where now” and today's route in Google Maps.</li>
    <li><b>Visits today</b> check-ins with notes and map link.</li>
    <li><b>Deliveries</b> vehicle, driver, invoice, delivered time and proof photo.</li>
    <li><b>On the phone</b> salesperson shares location and checks in at a shop.</li>
  </ul>""")

screen("Screens · Tally", "Tally sync: vouchers out, masters in",
       "Sales invoices, receipts and purchase receipts are queued and posted to TallyPrime automatically. Items, stock and debtor ledgers can be pulled in.",
       "tally", [("Queue and log", "every voucher posted exactly once, with its Tally voucher number."),
                 ("Auto-sync", "every minute when connected; failed vouchers retried, then flagged."),
                 ("Pull from Tally", "items, closing stock (optional) and Sundry Debtors with mobile numbers."),
                 ("Ledger mapping", "sales, GST, bank and purchase ledgers set per business.")])

page("Screens · Access", f"""
  <div class="head"><h2>Sign-in, signup and team</h2>
  <p class="lede">Each person signs in with their own email. New businesses can create an account themselves when signup is switched on. The owner adds people and removes access.</p></div>
  <div class="trio">
    <figure class="frame"><img src="{img('login')}" style="object-position:center"></figure>
    <figure class="frame"><img src="{img('signup')}" style="object-position:center"></figure>
  </div>
  <figure class="frame wide"><img src="{img('team')}" style="object-position:top"></figure>""")

page("Screens · Mobile", f"""
  <div class="head"><h2>Works on the phone</h2>
  <p class="lede">The same app runs in the phone browser: salespeople book orders and check in, drivers confirm delivery with a photo, owners approve and watch the numbers.</p></div>
  <div class="phones">
    <figure class="frame phone"><img src="{img('phone-dashboard')}"><figcaption>Owner dashboard</figcaption></figure>
    <figure class="frame phone"><img src="{img('phone-inbox')}"><figcaption>WhatsApp orders</figcaption></figure>
    <figure class="frame phone"><img src="{img('phone-field')}"><figcaption>Salesperson in the field</figcaption></figure>
  </div>""")

# ---------------------------------------------------------------- workflow diagrams 2
def chain(items, y=20, w=150, gap=36, x0=20):
    s = []
    for i, (t, sub, *k) in enumerate(items):
        x = x0 + i * (w + gap)
        s.append(node(x, y, w, 58, t, sub, k[0] if k else ""))
        if i: s.append(arrow(x - gap, y + 29, x - 4, y + 29))
    return s
proc = chain([("Low stock", "free + on order < reorder", "src"), ("Purchase order", "draft, supplier, godown"), ("Sent", "WhatsApp to supplier"),
              ("Goods receipt", "batch + expiry if tracked"), ("Stock in", "per godown"), ("Tally", "purchase voucher", "tally")], w=140, gap=24)
fefo = chain([("Order line", "50 strips PCM650", "src"), ("Lock stock row", "item + godown"), ("Skip expired", "PC24A11 expired", "gate"),
              ("Earliest first", "PC25B07 then PC25D19"), ("Reserve batches", "recorded on the line"), ("Dispatch", "consumes those batches")], w=140, gap=24)
tally = chain([("Invoice / receipt / GRN", "same transaction", "src"), ("Outbox", "pending vouchers"), ("Sync", "manual or every minute"),
               ("TallyPrime", "XML over port 9000", "tally"), ("Posted", "voucher number saved")], w=158, gap=30)
page("Workflow", f"""
  <div class="head"><h2>Purchases, batches and Tally</h2><p class="lede">Three supporting flows the demo can show in under two minutes each.</p></div>
  <h4 class="dl">Procure to stock</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(proc)}</svg>
  <h4 class="dl">Pharma order: first expiry, first out</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(fefo)}</svg>
  <h4 class="dl">Tally: every voucher posted exactly once</h4><svg viewBox="0 0 1000 98" class="diagram s">{DEFS}{"".join(tally)}</svg>
  <p class="note">Pull from Tally runs the other way: stock items, closing stock and Sundry Debtors are matched by Tally name, then name or phone. New customers start with a zero credit limit, so their orders wait for approval.</p>""")

# ---------------------------------------------------------------- platform
page("Platform", """
  <div class="head"><h2>Integrations, platform and security</h2>
  <p class="lede">Built to run on Microsoft Azure in India regions, with every integration switchable between a safe mock mode for demos and live mode for production.</p></div>
  <div class="grid3">
    <div class="box"><h3>Integrations</h3><ul>
      <li><b>WhatsApp Business Cloud API</b>: signed webhook, duplicate-safe, voice notes and photos stored; replies sent only after the order is saved</li>
      <li><b>TallyPrime</b>: sales, receipt and purchase vouchers; items, stock and debtor ledgers pulled in</li>
      <li><b>Azure AI Speech</b>: voice-note transcription (Hindi, Marathi, English)</li>
      <li><b>Azure AI Vision</b>: reading photos of order lists</li>
    </ul></div>
    <div class="box"><h3>Platform</h3><ul>
      <li>Spring Boot (Java 21) API and React web app in Azure Container Apps, auto-scaling</li>
      <li>Azure Database for PostgreSQL with 14-day backups</li>
      <li>Azure Blob Storage for photos and voice notes, accessed by managed identity</li>
      <li>Infrastructure as code (Bicep) and GitHub Actions: tests, then build, then deploy</li>
    </ul></div>
    <div class="box"><h3>Security and data</h3><ul>
      <li>Separate data per business; every query is scoped to the signed-in business</li>
      <li>Role checks on the server for every action; owner-only overrides are logged</li>
      <li>Login rate limiting, hashed passwords, signed sessions</li>
      <li>API not exposed to the internet; only the web app is public</li>
    </ul></div>
  </div>
  <div class="box wide quality"><h3>Built to hold up under load</h3>
    <p>Stress-tested with 50 simultaneous users per scenario: stock never oversold, invoice numbers never duplicated or skipped, payments never double-counted, expired batches never sold, and godown transfers never lost stock. 40 screen tests and a 21-step browser test cover every module on desktop and phone.</p></div>""")

# ---------------------------------------------------------------- demo script
script = [("0:00", "Dashboard", "owner@demo.in", "Sales today vs last week, receivables over 30 days, credit risk, low stock."),
          ("2:00", "WhatsApp orders", "", "Open Mahalaxmi. Show matching, tier price, free stock and credit. Confirm; the reply appears in the chat."),
          ("4:00", "Credit hold", "", "Open Shiv Shakti. Show the hold, then “Ask for payment first”; then approve the override as owner."),
          ("5:30", "Voice note", "", "Open Om Sai. Play the voice note, skip the unmatched changeover switch, confirm."),
          ("7:00", "Sales orders", "", "Pack, dispatch on MH12 AB 4521 (invoice + driver alert), deliver with a photo."),
          ("8:30", "Collections", "accounts@demo.in", "Record ₹24,600 from Shiv Shakti; it clears the 96-day bill first."),
          ("9:30", "Tally sync", "", "Push vouchers; show voucher numbers. Pull items and customers."),
          ("10:30", "Purchases", "owner@demo.in", "Order the suggested exhaust fans, send to supplier, receive goods."),
          ("12:00", "Pharma", "owner@pharma.demo.in", "Expiring stock, batch detail (expired batch skipped), licence block for Lifeline Chemists."),
          ("13:30", "Field", "owner@demo.in", "Who is live, today's route, visits, delivery proof. Show the phone view."),
          ("14:30", "Wrap-up", "", "Team page, roles, and what's needed to go live.")]
trs = "".join(f"<tr><td class='t'>{E(a)}</td><td><b>{E(b)}</b></td><td class='login'>{E(c)}</td><td>{E(d)}</td></tr>" for a, b, c, d in script)
page("Demo script", f"""
  <div class="head"><h2>15-minute demo script</h2>
  <p class="lede">Uses the built-in demo businesses. All passwords are Demo@1234. “Reset” by reloading the demo database between sessions.</p></div>
  <table class="script"><thead><tr><th>Time</th><th>Screen</th><th>Sign in as</th><th>Show</th></tr></thead><tbody>{trs}</tbody></table>""")

# ---------------------------------------------------------------- go-live
page("Next steps", """
  <div class="head"><h2>What it takes to go live</h2>
  <p class="lede">The software is complete for a pilot. These are the inputs needed from the distributor and the one-time setup on Azure and Meta.</p></div>
  <div class="two">
    <div class="box"><h3>From the distributor</h3><ol>
      <li>Item list with how retailers usually write each item (or pull it from Tally)</li>
      <li>Customer list with WhatsApp numbers, price tier and credit limit</li>
      <li>Godowns, vehicles with driver numbers, and the team with roles</li>
      <li>Tally company name and ledger names; a way for the cloud to reach the Tally PC (VPN or small relay)</li>
      <li>For pharma: batch-tracked items, prescription items, customers' drug licences</li>
    </ol></div>
    <div class="box"><h3>One-time setup</h3><ol>
      <li>Azure subscription and resource group (Central India); deploy runs from GitHub</li>
      <li>WhatsApp Business number on the Cloud API; webhook pointed at the app</li>
      <li>Meta-approved templates for payment reminders, driver alerts and purchase orders</li>
      <li>Speech language for voice notes (Hindi, Marathi or English)</li>
      <li>Pilot: 2–4 weeks with one distributor, then roll out</li>
    </ol></div>
  </div>
  <div class="box wide"><h3>Good to know</h3><p>Voice-note and handwriting reading will occasionally need a person to correct a line before confirming; the draft always shows the original words. Routes open in Google Maps rather than a map drawn inside the app.</p></div>""")

# ---------------------------------------------------------------- render
CSS = """
@page { size: A4 landscape; margin: 0; }
:root { --ink:#121820; --ink2:#46505e; --muted:#7a8494; --line:#e1e5eb; --bg:#f3f5f8; --accent:#256abf; --soft:#e7effa; --good:#0a7d0a; --bad:#c23232; --warn:#9a6400; }
* { box-sizing: border-box; }
html, body { margin:0; font-family: "Inter", system-ui, sans-serif; color: var(--ink); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 297mm; height: 210mm; padding: 14mm 16mm 12mm; position: relative; page-break-after: always; overflow: hidden; display: flex; flex-direction: column; gap: 5mm; background:#fff; }
.page:last-child { page-break-after: auto; }
.runner { position:absolute; top:6mm; left:16mm; right:16mm; display:flex; justify-content:space-between; font-size:7.5pt; color:var(--muted); letter-spacing:.06em; text-transform:uppercase; font-weight:600; }
.runner .b { color: var(--accent); }
.foot { position:absolute; bottom:5.5mm; left:16mm; right:16mm; display:flex; justify-content:space-between; font-size:7.5pt; color:var(--muted); }
h1,h2,h3,h4 { margin:0; font-family: "Inter Display","Inter",sans-serif; text-wrap: balance; }
h2 { font-size: 19pt; font-weight: 650; letter-spacing:-.01em; }
h3 { font-size: 11pt; font-weight: 650; margin-bottom: 2mm; }
h4 { font-size: 8pt; text-transform: uppercase; letter-spacing: .07em; color: var(--muted); font-weight: 650; margin-bottom: 2mm; }
.head { display:flex; flex-direction:column; gap:1.5mm; }
.lede { margin:0; font-size: 10pt; color: var(--ink2); line-height:1.45; max-width: 230mm; }
.screen-row { display:grid; grid-template-columns: 1fr 66mm; gap: 6mm; flex:1; min-height:0; }
.frame { margin:0; border:1px solid var(--line); border-radius: 3mm; overflow:hidden; background: var(--bg); box-shadow: 0 1.5mm 5mm rgba(18,24,32,.08); min-height:0; }
.frame img { width:100%; height:auto; display:block; }
.frame.phone img, .phones figure img { height:100%; object-fit: cover; object-position: top; }
.screen-row .frame { max-height: 140mm; align-self:start; }
.modal-shot { background:#fff; display:flex; align-items:flex-start; justify-content:center; }
.modal-shot img { width:auto; max-width:100%; max-height:122mm; margin:0 auto; }
aside { display:flex; flex-direction:column; gap:2mm; }
ul.points { margin:0; padding:0; list-style:none; display:grid; gap:3mm; font-size: 9pt; line-height:1.4; color: var(--ink2); }
ul.points li { padding-left: 4mm; border-left: 2px solid var(--accent); }
ul.points b { color: var(--ink); display:block; font-weight:600; }
ul.points.cols { grid-template-columns: repeat(4, 1fr); gap: 4mm; }
.pair { display:grid; gap:6mm; min-height:0; align-items:start; }
.pair .frame { max-height: 122mm; align-self:start; }
.two { display:grid; grid-template-columns: 1fr 1fr; gap: 6mm; }
.grid3 { display:grid; grid-template-columns: repeat(3,1fr); gap: 5mm; }
.box { border:1px solid var(--line); border-radius: 3mm; padding: 5mm 6mm; background:#fff; font-size: 9.2pt; line-height:1.45; color: var(--ink2); }
.box ul, .box ol { margin:0; padding-left: 4.5mm; display:grid; gap: 1.6mm; }
.box b { color: var(--ink); font-weight:600; }
.box p { margin:0; }
.box.problem { background:#fbf3f3; border-color:#f0d6d6; } .box.problem h3 { color: var(--bad); }
.box.solution { background:#eef5ee; border-color:#d3e8d3; } .box.solution h3 { color: var(--good); }
.box.quality { background: var(--soft); border-color:#cddcf2; }
.pillars { display:grid; grid-template-columns: repeat(7,1fr); gap: 3mm; }
.pillars div { border-top: 3px solid var(--accent); padding-top: 2.5mm; font-size: 8.6pt; }
.pillars b { display:block; font-weight:650; margin-bottom: 1mm; }
.pillars span { color: var(--muted); }
.diagram { width:100%; height:auto; }
.diagram .n rect { fill:#fff; stroke:#c9d2de; stroke-width:1.2; }
.diagram .n.src rect { fill: var(--soft); stroke:#9fbde6; }
.diagram .n.gate rect { fill:#fdf2d8; stroke:#e6c374; }
.diagram .n.tally rect { fill:#e4f4e4; stroke:#9ccf9c; }
.diagram .t { font: 600 13px Inter, sans-serif; fill: var(--ink); text-anchor: middle; }
.diagram .s { font: 11px Inter, sans-serif; fill: var(--muted); text-anchor: middle; }
.diagram .a { stroke:#5b6675; stroke-width:1.4; }
.diagram .a.dash { stroke-dasharray: 3 3; }
.diagram .al { font: 11px Inter, sans-serif; fill: var(--warn); text-anchor: middle; }
.diagram .al.l { text-anchor: start; }
.diagram.s { margin-bottom: 2mm; }
.dl { margin-top: 1mm; }
.steps { display:grid; grid-template-columns: repeat(5,1fr); gap: 4mm; font-size: 8.8pt; line-height:1.45; color: var(--ink2); }
.steps b { display:block; color: var(--ink); margin-bottom: 1mm; }
.note { font-size: 9pt; color: var(--ink2); margin: 0; max-width: 230mm; }
table { border-collapse: collapse; width:100%; font-size: 9pt; }
.roles th, .roles td { border-bottom:1px solid var(--line); padding: 2.2mm 3mm; text-align:center; }
.roles thead th { font-size: 8pt; text-transform: uppercase; letter-spacing:.06em; color: var(--muted); }
.roles tbody th { text-align:left; font-weight:500; }
.roles td.yes { color: var(--good); font-weight:700; } .roles td.no { color:#b8bfca; } .roles td.part { color: var(--warn); font-size: 8.3pt; }
.script th { text-align:left; font-size: 8pt; text-transform: uppercase; letter-spacing:.06em; color: var(--muted); padding: 2mm 3mm; border-bottom: 1px solid var(--line); }
.script td { padding: 2.4mm 3mm; border-bottom:1px solid var(--line); vertical-align: top; color: var(--ink2); }
.script td.t { font-variant-numeric: tabular-nums; color: var(--accent); font-weight:600; width: 16mm; }
.script td.login { font-family: "DejaVu Sans Mono", monospace; font-size: 8pt; width: 44mm; }
.script td b { color: var(--ink); }
.trio { display:grid; grid-template-columns: 1fr 1fr; gap: 6mm; height: 68mm; }
.trio .frame { height: 70mm; display:flex; align-items:center; justify-content:center; background:#f3f5f8; }
.trio .frame img { width:auto; height:100%; }
.frame.wide { max-height: 64mm; }
.phones { display:grid; grid-template-columns: repeat(3, 1fr); gap: 10mm; flex:1; min-height:0; padding: 0 20mm; }
.frame.phone { border-radius: 5mm; height: 142mm; background:#fff; }
.phones figure { display:flex; flex-direction:column; }
.phones figure img { flex:1; min-height:0; }
figcaption { font-size: 8.5pt; text-align:center; padding: 2mm; color: var(--ink2); background:#fff; border-top:1px solid var(--line); }
.pair .frame.phone { height: 122mm; max-height:122mm; }
/* cover */
.cover-page { padding:0; }
.cover { display:grid; grid-template-columns: 1.05fr 1fr; height:100%; }
.cover-text { padding: 26mm 0 18mm 20mm; display:flex; flex-direction:column; gap: 6mm; }
.brand { display:flex; align-items:center; gap:3mm; font-weight:700; font-size: 13pt; }
.logo { width:9mm; height:9mm; border-radius: 2mm; background: var(--accent); color:#fff; display:grid; place-items:center; font-size: 12pt; }
.cover h1 { font-size: 32pt; line-height:1.08; font-weight:700; letter-spacing:-.02em; margin-top: 14mm; max-width: 140mm; }
.cover .sub { font-size: 13pt; color: var(--ink2); margin:0; }
.cover .tags { font-size: 10pt; color: var(--accent); font-weight:600; margin:0; }
.cover-meta { margin-top:auto; display:flex; gap: 8mm; font-size: 8.5pt; color: var(--muted); }
.cover-art { background: linear-gradient(160deg, #e7effa, #cfdff5); position:relative; overflow:hidden; }
.cover-art img { position:absolute; border-radius: 3mm; box-shadow: 0 4mm 12mm rgba(18,40,80,.25); border:1px solid #c9d6ea; }
.cover-art .c1 { width: 190mm; left: 18mm; top: 26mm; }
.cover-art .c2 { width: 52mm; left: 12mm; top: 92mm; border-radius: 5mm; }
"""
out = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>DistributorOS demo guide</title><style>', CSS, "</style></head><body>"]
n = len(pages)
for i, (section, body, cls) in enumerate(pages, 1):
    run = "" if cls == "cover-page" else f'<div class="runner"><span class="b">DistributorOS</span><span>{E(section)}</span></div><div class="foot"><span>Product demo guide · Demo data is fictional</span><span>{i} / {n}</span></div>'
    out.append(f'<section class="page {cls}">{run}{body}</section>')
out.append("</body></html>")
pathlib.Path("/home/claude/demo-pdf/guide.html").write_text("".join(out))
print(n, "pages")
