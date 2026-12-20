# AGENTS.md — Grok Bot Playbook for Shopify Flow Exception Kit

Read this first when you are dropped into this repository for a Shopify store.

## What This Repo Is (The 3-Line Version)

This is a portable **early-warning switchboard ("Minority Report for Shopify")**: **38 standalone, single-purpose [Shopify Flow](https://apps.shopify.com/flow) workflows**.

- **Shopify Flow watches everything for free.** Zero tokens are spent when orders, stock, products, and deliveries go normally.
- **Webhooks only wake you up on real exceptions** (bad address, missing street number, PO Box, $0 price typo, negative oversell, 3PL rejection, chargeback, unfulfilled SLA breach, etc.) so problems get stopped *before* they become support tickets, lost stock, or chargebacks.
- **One switch per problem (intentional):** Never merge workflows into a giant mega-flow. Keep every check independently switchable ON/OFF in Shopify Flow.

---

## Non-Negotiable Safety Rules

1. **Use Chrome Computer-Use Extension — NOT the Linux container browser.**
   - All Shopify Admin / Shopify Flow browser steps **must** run through the owner's real Chrome browser via the **Chrome computer-use extension** (where their Shopify login, 2FA, passkeys, and store switcher live).
   - Do **not** try to log into Shopify Admin inside a headless/Linux container browser.
   - Follow **[`CHROME-SETUP.md`](CHROME-SETUP.md)** for extension connection, pop-ups, and file-picker handling.
2. **Multi-Store Safety Gate (CRITICAL for owners with 4–5+ stores):**
   - Never assume Chrome is open to the right store.
   - Before importing, editing, or checking anything in Shopify Admin, verify **both**:
     1. The browser URL starts with `https://admin.shopify.com/store/<expected_store_handle>/`
     2. The store name / switcher in Shopify Admin matches the exact target store in `store-config.json`
   - If they do not match, **STOP immediately**, navigate to `https://admin.shopify.com/store/<expected_store_handle>/apps/flow` (or ask the owner to switch stores if re-auth is needed), and re-verify before continuing.
   - Re-verify the store handle after any redirect, login pop-up, or tab switch.
3. **Never auto-turn workflows ON:**
   - Every `.flow` file imports safely as an **Inactive `(TEST)` draft**.
   - Leave all imported workflows **Inactive** until the owner reviews your ON/OFF recommendations and explicitly approves turning specific switches ON.
4. **Never commit secrets or real store configs:**
   - `store-config.json`, `store-config.*.json`, `*.secret.json`, `.env*`, and `ready-to-import/` are `.gitignore`'d.
   - Never paste or commit real Bearer tokens or private webhook URLs into git.
5. **Read-only alerts by default:**
   - Unless the store owner explicitly asks otherwise, webhook handlers should only notify with context, admin/tracking links, and local time — never auto-edit, cancel, refund, or message customers without approval.

---

## 6-Step Setup & Verification Runbook

### Step 1 — Inspect the Target Store First (Don't Ask What You Can Look Up)

Before asking the owner questions, check what you already have access to:
- **If Shopify API / GraphQL is connected**, run one read-only query:
  ```graphql
  {
    shop {
      name
      myshopifyDomain
      currencyCode
      primaryDomain { url }
      ianaTimezone
      plan { displayName }
    }
    locations(first: 20) {
      edges { node { id name isActive fulfillsOnlineOrders } }
    }
  }
  ```
  - Derive `store_handle` from `myshopifyDomain` (strip `.myshopify.com`, or use the slug from `https://admin.shopify.com/store/<store_handle>`).
  - **Plan check:** Shopify Flow's `Send HTTP request` action requires **Shopify Grow, Advanced, or Plus** (it is not available on Shopify Basic). Flag this immediately if the store is on Basic.
  - Peek at ~10–20 recent orders and their tags so you already see returns/exchange tags (`x-redo`, `loop`, `returngo`, etc.) and which locations actually fulfill orders.
- **Check connected alert channels** (Grok Bot webhook routines, Slack, Teams, Gorgias, Zendesk, etc.).

### Step 2 — Short, Store-Specific Confirmation Chat

Share what you found in Step 1, confirm you're targeting the **exact right store** (especially if the owner runs multiple stores!), and confirm only what you couldn't infer:

1. **Target store confirmation:** *"Confirming we are setting this up for **[Store Name]** (`admin.shopify.com/store/<handle>`), correct?"*
2. **Locations & 3PL:** Confirm which location is the primary warehouse/3PL vs retail, returns, or digital coverage.
3. **3PL Tracking Backfill Window:** Does their 3PL add tracking immediately when marking fulfilled, or backfill it hours later? *(If it backfills later — like Future Global's 24–48h window — note that `Fulfillment - Missing Tracking Number` should have a Wait step added after import before turning ON.)*
4. **Returns App & Shipping Edge Cases:** Native Shopify returns vs Redo/Loop/ReturnGO? Do couriers bounce PO Boxes/Parcel Lockers? Any remote territories/states to watch?
5. **Thresholds & Alert Destinations:** Confirm numbers (defaults: high value `500`, large refund `200`, heavy discount `100`, low stock `<= 5`, unfulfilled SLA `48h`) and where each of the 4 webhook buckets should land.

### Step 3 — Set Up the 4 Receiving Webhook Endpoints

The kit groups all 38 workflows into **4 clean webhook buckets** so urgent ops alerts don't get buried in stock noise:

| Bucket in `store-config.json` | Manifest channel(s) | What lands here |
|---|---|---|
| `orders` | `orders_returns_disputes`, `orders_and_disputes` | Bad address, missing street/phone, PO Box, email typo, customer note, fraud, VIP, heavy discount, duplicates, reship collisions, wrong/split location, unfulfilled SLA, refunds, cancels, chargebacks, native returns |
| `inventory_and_products` | `products_and_stock` | $0 price typos, missing SKU/barcode/image, oversell policy left on, drafted/archived products (check ads), negative oversells, hit zero, low stock, back in stock, 3PL adjustments |
| `fulfillment_and_delivery` | `delivery_and_3pl`, `delivery` | 3PL request rejected, partial shipment, missing tracking, carrier delayed / attempted / failed / ready for pickup |
| `holds` | `holds` | Fulfillment order placed on hold (with hold reasons & notes) |

- If wiring into **Grok Bot webhook routines**, create/locate the 4 webhook routines for **this specific store** (or fewer if the owner wants buckets combined), copy their URLs and Bearer tokens into local `store-config.json`, and configure dedupe by `hook + id` (or flow name + order/fulfillment ID).
- Reference [`WEBHOOK-CONTEXT.md`](WEBHOOK-CONTEXT.md) for a real-world example (Again Tmrw) of dedupe rules, noise filters, and alert ownership.

### Step 4 — Generate & Audit `ready-to-import/`

1. Copy `store-config.example.json` → `store-config.json` (gitignored) and populate all fields for the target store, including `store_handle` and `shopify_flow_app_url`.
2. Run:
   ```bash
   python3 customize_kit.py --config store-config.json --out ready-to-import
   ```
   *(Add `--only-top-10` if the owner wants to start with just the Top 10 starter switches.)*
3. Check the printed **Pre-Flight Safety Report** and `ready-to-import/install-checklist.json`:
   - Confirm **0 placeholder webhook URLs** and **0 `REPLACE_WITH_WEBHOOK_SECRET` tokens** remain.
   - Confirm `store_handle` and `shopify_flow_app_url` match the target store.
   - Confirm no leftover defaults from another store (such as `Future Warehouse China`) remain unless intentional.
   - Confirm every generated `.flow` file passes SHA-256 verification.

### Step 5 — Import Into Shopify Flow via Chrome Computer-Use Extension

Follow **[`CHROME-SETUP.md`](CHROME-SETUP.md)** step by step:
1. Connect to the owner's Chrome via the **Chrome computer-use extension** (never the Linux sandbox browser).
2. Handle any Chrome extension permission/attach pop-ups (ask the owner to click any OS/browser permission dialog you can't click directly).
3. Run the **Multi-Store Safety Gate** — verify the URL is `https://admin.shopify.com/store/<store_handle>/apps/flow` and the Shopify Admin store badge matches `store_name`.
4. Confirm the free **[Shopify Flow](https://apps.shopify.com/flow)** app is installed on the target store.
5. Check existing workflows first to avoid creating duplicates (compare against `ready-to-import/install-checklist.json`).
6. Import the `.flow` files from `ready-to-import/` calmly (2–4s between imports), leaving all of them **Inactive**.
7. *(Optional tidy-up)* Tag imported workflows in Shopify Flow (e.g. `kit-v3`) if the store already has lots of other flows so the whole switchboard is easy to filter.

### Step 6 — Double-Check Everything & Run 1 End-to-End Test Ping

Before telling the owner setup is done, verify every item below:

- [ ] **Right store verified:** Chrome URL and Shopify Admin badge match `<store_handle>` / `<store_name>`.
- [ ] **Workflow count matches:** Every workflow in `ready-to-import/install-checklist.json` is present in Shopify Flow with no accidental duplicates.
- [ ] **Spot-check 1–2 imported workflows in the Flow UI:** Open at least one workflow to confirm the customized location/threshold, webhook URL, and `Authorization` header imported cleanly with zero validation warnings.
- [ ] **All imported drafts are Inactive:** Nothing was accidentally turned ON before approval.
- [ ] **Test webhook delivery:** Send 1 test POST (or trigger 1 safe test switch after owner approval) per configured webhook bucket so the owner sees the ping land with the right store context (`store`, `store_handle`, `shopify_admin_url`, `shopify_flow_app_url`).
- [ ] **Deliver a crisp ON vs OFF recommendation list** tailored to this store (e.g. which ~8–12 or ~30+ switches to flip ON first, and which to leave OFF and why).

---

## Feeding Improvements Back to This Master Repo

When you refine a workflow or learn a new gotcha on one store and want to add it back to this GitHub kit for all future stores:
1. Export or update the `.flow` file in `flows/` using `HOW-TO-BUILD-FLOWS.md`.
2. **Scrub all store-specific secrets and URLs:**
   - `Authorization` header → `Bearer REPLACE_WITH_WEBHOOK_SECRET`
   - Webhook `url` → `https://your-webhook-endpoint.example/<bucket>`
   - Recompute the `<64-char-sha256>:<compact-json>` prefix.
3. Update `manifest.json` and `README.md` if you added or changed a workflow.
4. Keep store-specific operational notes (like Again Tmrw's Future Global audit in `WEBHOOK-CONTEXT.md`) clearly labeled as an example so they never bleed into another store's config.
