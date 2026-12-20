# Start Here — 60-Second Setup Launchpad

**Copy & paste this one line into Grok Bot (or any AI assistant) to get set up:**

> `Read AGENTS.md, START-HERE.md, and CHROME-SETUP.md in this repo and install/verify this Shopify Flow kit on my store (double-check you're on the exact right store in Chrome first).`

---

### What's in this folder? (The 5-line version)
- **Minority Report for Shopify, built on [Shopify Flow](https://apps.shopify.com/flow)** (Shopify's free official automation app under **Shopify Admin → Apps → Flow**). *Note: Shopify Flow's `Send HTTP request` action requires Shopify **Grow, Advanced, or Plus**.*
- **38 standalone, single-purpose Shopify Flow safety switches** (bad addresses, missing street numbers, PO Boxes, email typos, $0 price typos, negative oversells, 3PL rejections, unfulfilled SLA alerts, chargebacks, and more). Each check is its own switch so you can turn 1 or 2 on/off anytime without touching anything else.
- **Zero tokens spent when things go normally** — Shopify Flow watches your store for free and only pings your bot/team when an actual exception happens.
- **Zero risk to import** — every workflow is prefixed with `(TEST)` and imports as **Inactive (Draft)**, so nothing fires until you intentionally flip it ON.
- **100% stack-agnostic & secret-free** — works across any of your Shopify stores, any 3PL or in-house warehouse, any returns app, any country/currency, and any alert channel (Grok Bot, Slack, Teams, Gorgias, Zendesk, etc.). Real webhook URLs and Bearer tokens stay in `.gitignore`'d local config files (`store-config.json`, `ready-to-import/`) and are never committed to GitHub.

---

## Grok Bot Setup Playbook (5 Chill Phases)

If you are Grok Bot (or an AI assistant) reading this for a store owner, follow these 5 phases naturally like a sharp ops teammate — **not** like a stiff intake form.

### Phase 1 — Silent Capability & Stack Check (Don't Ask What You Can See!)
Before asking the owner a single question, quietly check what's already connected:
1. **Shopify connector available?** If yes, run one read-only GraphQL query to pull the store's real name, `myshopifyDomain` (for `store_handle` / `shopify_flow_app_url`), currency, primary domain, timezone, and Shopify Locations:
   ```graphql
   {
     shop { name myshopifyDomain currencyCode primaryDomain { url } ianaTimezone }
     locations(first: 20) { edges { node { id name isActive fulfillsOnlineOrders } } }
   }
   ```
   Also peek at a few recent orders/tags if available so you already know whether they use Redo, Loop, ReturnGO, etc.
2. **Connected alert/helpdesk tools?** Check which channels are already wired up (Slack, Microsoft Teams, Gorgias, Zendesk, Klaviyo, Lark, email, or Grok Bot chat itself).
3. **Choose Import Track:**
   - **Track A (Chrome Computer-Use Extension — Recommended):** Use the **Chrome computer-use extension** attached to the owner's real Chrome browser (never the Linux container browser!). Follow **[`CHROME-SETUP.md`](CHROME-SETUP.md)** to handle extension/file-picker pop-ups and **verify you are on the exact target store** before importing or double-checking anything.
   - **Track B (No Browser Access / Owner Prefers Clicking):** You will generate the tailored `.flow` files into `ready-to-import/` and give the owner a super clean 5-step click-by-click guide (starting with the Top 10 if they don't want to click 38 times!).

### Phase 2 — Short, Chill 5-Question Interview
Share what you already found in Phase 1 (so they know you did your homework!), then ask these 5 things naturally:
1. **Locations & Fulfillment:** *"I saw your Shopify locations are [X, Y, Z]. Which one is your main 3PL/warehouse, and which ones are retail, returns, or digital?"*
2. **Returns & Exchanges App:** *"Do you use an app like Redo, Loop, ReturnGO, or AfterShip — or native Shopify self-serve returns?"*
3. **Shipping & Regions:** *"Confirming your home country/currency is [X] — do any of your couriers bounce PO Boxes/Parcel Lockers, and are there remote regions (like HI/AK/PR or islands) that need extra eyes?"*
4. **Where Alerts Should Land:** *"Where do you want pings to go (Grok Bot chat, Slack, Teams, Gorgias/Zendesk)? Want urgent CS/ops catches as instant pings and lower-urgency stock/merch signals in a daily digest?"*
5. **Your Store's Thresholds:** *"What feels like a real 'stop and look' number for your store? Defaults are: VIP high-value order `500`, large refund `200`, heavy discount `100`, low stock `<= 5`, and unfulfilled SLA `48 hours`."*

### Phase 3 — Generate Tailored `.flow` Files (`customize_kit.py`)
1. Copy `store-config.example.json` → `store-config.json` (already in `.gitignore` — **never commit or share** `store-config.json` or `ready-to-import/`!).
2. Fill in the owner's `store_handle` / `shopify_flow_app_url` (e.g. `https://admin.shopify.com/store/<handle>/apps/flow`), locations, country code, timezone, thresholds, and webhook URLs + Bearer tokens. `customize_kit.py` injects `store`, `store_handle`, `shopify_admin_url`, and `shopify_flow_app_url` into every generated webhook payload automatically so alerts always carry store & admin link context.
3. Run the zero-dependency generator:
   ```bash
   python3 customize_kit.py --config store-config.json --out ready-to-import
   ```
   *(For Track B owners who want to start light, add `--only-top-10` to generate just the Top 10 starter switches first!)*
4. Confirm `customize_kit.py` reports **valid SHA-256 checksums** for every generated file.

### Phase 4 — Import Safely (All Inactive Drafts)
- **Prerequisite:** Make sure the free **[Shopify Flow](https://apps.shopify.com/flow)** app is installed on the target store (and the store is on Shopify Grow, Advanced, or Plus so `Send HTTP request` is available).
- **Track A (Chrome Computer-Use Extension — see [`CHROME-SETUP.md`](CHROME-SETUP.md)):**
  - **Must use the Chrome computer-use extension** in the owner's real Chrome browser — **not** the bot's Linux container browser.
  - **Multi-Store Safety Check FIRST:** If the owner manages 4–5 stores, double-check that Chrome's URL matches `https://admin.shopify.com/store/<store_handle>/apps/flow` AND the Shopify Admin store badge matches `store_name` before clicking **Import**.
  - Handle any Chrome extension permission pop-ups or native OS file picker dialogs calmly (pause and ask the owner to click if an OS/Chrome prompt blocks automation).
  - Upload each file from `ready-to-import/` steadily (2–4s pause between imports), then double-check against `ready-to-import/install-checklist.json` that everything imported with no duplicates. **NEVER turn any workflow ON automatically.**
- **Track B (Manual Click-by-Click — takes ~2 minutes for Top 10):**
  1. Open **Shopify Admin → Apps → Flow** (double-check you're in the right store!).
  2. Click **Import** (top right).
  3. Select the `.flow` file(s) from the `ready-to-import/` folder.
  4. Click **Import** in the modal — every file lands safely as **Inactive (Draft)**, so zero risk!
  5. Repeat for the switches you want on the shelf (start with the Top 10 if you want to move fast, or load all 38 so the whole menu is sitting ready).

### Phase 5 — Walk Through ON vs OFF & Run 1 Quick Test Ping
1. Recommend a tailored **Top 8–12 starter set** for *their* specific store — explaining clearly why each one goes ON and why others stay OFF (see `README.md` for Store A vs Store B examples).
2. Wire up the receiving end (Grok Bot webhook routines, Slack/Teams channels, or helpdesk ticket routing — splitting urgent CS/ops alerts from merch/inventory digests).
3. Flip on **one** low-risk test switch (or trigger a quick test webhook ping) so the owner sees an alert land end-to-end with their own eyes before flipping on the rest!

---

## Files in This Folder
- **`AGENTS.md`** — Full Grok Bot setup, multi-store safety, and post-install verification runbook.
- **`CHROME-SETUP.md`** — Quick how-to guide for using the **Chrome computer-use extension** (not Linux browser), handling pop-ups, and verifying the right Shopify store before importing.
- **`START-HERE.md`** *(you are here)* — 60-second launchpad & Grok Bot 5-phase setup playbook.
- **`README.md`** — Full plain-English guide to all 38 `(TEST)` workflows (what each catches, why it prevents CS tickets, and when to turn it ON vs OFF).
- **`HOW-TO-BUILD-FLOWS.md`** — Engineering playbook for building brand-new `.flow` files from scratch + every Shopify Flow quirk we solved.
- **`WEBHOOK-CONTEXT.md`** — Real-world reference example (Again Tmrw) showing webhook routine mapping, dedupe rules, and the 48-hour Wait note for delayed-tracking 3PLs.
- **`store-config.example.json`** — 1-screen config template for your store's handle, locations, thresholds, and webhooks.
- **`customize_kit.py`** — Zero-dependency Python 3 script that customizes all 38 (or `--only-top-10`) `.flow` files, runs pre-flight safety checks, writes `ready-to-import/install-checklist.json`, and recomputes SHA-256 checksums automatically.
- **`manifest.json`** — Machine-readable index of all 38 workflows, triggers, and editable fields.
- **`flows/`** — All 38 secret-free, plug-and-play `.flow` templates.
