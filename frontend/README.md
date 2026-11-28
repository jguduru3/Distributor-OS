# DistributorOS web app (frontend)

React 18 + TypeScript + Vite. Better Analytics design system, responsive for desktop, tablet and phone.

## Structure

Feature folders on top of a small shared layer. Features never import from `app/`; shared code never imports from features.

```
src/
├── app/                    Application shell
│   ├── main.tsx            Entry point (router, toasts, fonts, global styles)
│   ├── App.tsx             Session check, navigation, layout (sidebar, top bar, phone tab bar)
│   ├── theme.ts            Light / dark / match-device appearance
│   └── useTableLabels.ts   Lets every table reflow into cards on phones
├── features/               One folder per business module
│   ├── auth/               Sign in, sign up
│   ├── dashboard/
│   ├── inbox/              WhatsApp orders (+ draft.ts: draft order maths)
│   ├── orders/             Sales orders, new order
│   ├── inventory/          Stock, godowns, batches
│   ├── purchases/
│   ├── customers/          Customers, pricing tiers, credit
│   ├── collections/
│   ├── field/              Salespeople and deliveries
│   ├── tally/
│   └── team/
├── shared/                 Reusable, feature-agnostic code
│   ├── api/client.ts       HTTP client, auth token, API types
│   ├── auth/session.tsx    Current user context and role checks
│   ├── ui/                 Components (ui.tsx), charts, icons
│   ├── lib/format.ts       Rupee, lakh/crore, dates
│   ├── styles/global.css   Design tokens and layout (Better Analytics)
│   └── assets/             Logos
└── test/                   Vitest + Testing Library suites and mocks
```

## Commands

```bash
npm ci
npm run dev        # http://localhost:5173, proxies /api to :8080
npm test           # 40 unit and page tests
npm run build      # type-check + production build into dist/
```

The production image (`Dockerfile`) serves `dist/` from nginx with security headers and proxies `/api` to the backend.
