> **New here?** Open **[`START-HERE.md`](START-HERE.md)** for the 60-second launchpad. **AI / Grok Bot?** Start with **[`AGENTS.md`](AGENTS.md)** and **[`CHROME-SETUP.md`](CHROME-SETUP.md)**.

# Shopify Flow Exception Kit — Plug-and-Play Starter Pack (38 `(TEST)` Switches)

Hey — welcome. Grab a coffee, this is way simpler than it looks.

This repo is a portable, Minority-Report-style early-warning package of **38 single-purpose [Shopify Flow](https://apps.shopify.com/flow) workflows** you can copy across any of your Shopify stores. Every single one imports cleanly into Shopify Flow (**Shopify Admin → Apps → Flow**) as an **Inactive `(TEST)` draft** until you decide you want it. Nothing fires by accident, every check is its own independent switch so you can turn 1 or 2 on/off at a time without breaking anything else, and nothing is locked to a specific 3PL, country, returns app, or helpdesk.

> **Plan note:** Shopify Flow itself is free, and the `Send HTTP request` webhook action requires **Shopify Grow, Advanced, or Plus**.

---

## What This Is & Why We Built It ("Minority Report / Zero-Token Nervous System")

Most store ops teams only find out something broke **5 days after checkout**, when a frustrated customer emails support asking where their parcel is — or when an oversold SKU silently burns ad spend all weekend.

The usual fix people try is having an AI bot poll Shopify every 10 minutes asking *"anything broken yet?"*. That burns tokens all day for nothing.

**This kit flips that completely:**
- **Shopify Flow sits quietly inside Shopify for free**, watching every order, fulfillment, delivery event, product edit, inventory change, refund, dispute, and return in real time.
- **Zero tokens are spent when things go normally.** These webhooks are strictly conditional — they do not fire on normal orders.
- The second an actual exception happens (missing street number, PO Box on a courier that bounces them, $0 price typo, negative oversell, 3PL rejecting an order, product drafted while ads are still running), Shopify Flow fires a tiny webhook **minutes after it happens** and wakes up Grok Bot (or Slack / Teams / your helpdesk) with the exact context to stop the problem *before* it turns into a support ticket.
- **One switch per problem (KISS):** Instead of one giant tangled mega-workflow where turning it off breaks 10 other things, every single check is its own standalone `(TEST) <Area> - <Exact Issue>` workflow. Flip any switch ON or OFF in one click.

> **Security:** Every `.flow` file in `flows/` uses placeholder webhook URLs and `Bearer REPLACE_WITH_WEBHOOK_SECRET`. Zero real tokens or live store webhook IDs live in this repo — safe to copy between your own stores or share publicly.

---

## How Grok Bot Should Set This Up (Just Have a Chill Conversation)

If you're handing this repo to **Grok Bot** (or another AI) to deploy on one of your Shopify stores, tell it to read **`AGENTS.md`** and **`CHROME-SETUP.md`** first. **Don't assume anything about the target store's stack** — and if you manage 4–5 Shopify stores, make sure Grok Bot uses the **Chrome computer-use extension** (not its Linux container browser) and **double-checks that Chrome is on the exact target store URL** before importing or editing a single workflow.

### Before asking a single question, look up what you can automatically
If Grok Bot has Shopify access, run a quick read-only check first so you don't ask lazy questions you could answer yourself:
```graphql
{
  shop { name myshopifyDomain currencyCode primaryDomain { url } ianaTimezone }
  locations(first: 20) { edges { node { id name isActive fulfillsOnlineOrders } } }
}
```
Check a handful of recent orders/tags too so you already see what returns/exchange tags or apps are active.

### Then run this chill 3-step rollout conversation

#### Step 1 — Drop all 38 `(TEST)` drafts into the store first (all Inactive)
Customize the store's real location names, home country, timezone, currency thresholds, and webhook URLs/tokens, then import **all 38 `.flow` files as Inactive drafts**.
- **Zero risk:** Nothing fires while they're Inactive.
- **Full menu on the shelf:** The entire library is now sitting cleanly in Shopify Admin → Apps → Flow, ready to test and toggle on whenever the store grows into a new check.

#### Step 2 — Walk through what goes ON vs what stays OFF (and WHY)
Have a normal, natural chat with the store owner — ask:
1. **Fulfillment & Locations:** *"I see your Shopify locations are [X, Y, Z]. Which one is your main warehouse/3PL, and which ones are retail, returns, or digital?"*
2. **Returns & Exchanges:** *"Do you use an app like Redo, Loop, ReturnGO, or AfterShip — or native Shopify self-serve returns?"*
3. **Shipping & Regions:** *"What's your home country/currency? Do your couriers bounce PO Boxes/Parcel Lockers, and are there remote zones (like HI/AK/PR, rural islands, or international DDP lanes) that need extra eyes?"*
4. **Volume & Alert Fatigue:** *"Roughly how many orders a day do you do, and what feels like a real 'stop and look' threshold for VIP high-value orders, big refunds, heavy discounts, fulfillment SLA hours, and low-stock warnings?"*

**Why every store toggles a different subset (real examples):**
- **Store A** (small AU/US brand shipping in-house, no returns app, high AOV): turns **ON** `Return - Native Shopify Return Requested`, `Order - International`, `Order - High Value`, `Order - Has Customer Note`, `Stock - Oversold (Negative)`, and `Product - Drafted or Archived (Check Ads)`. Leaves `Fulfillment - 3PL Request Rejected` and `Stock - 3PL Location Adjusted Up/Down` **OFF** because they pack in-house.
- **Store B** (high-volume brand on an overseas 3PL + Loop/Redo returns, 400 orders/day): turns **ON** `Order - Bad Shipping Address`, `Order - Missing Street Number`, `Order - Missing Phone Number`, `Order - Wrong Fulfillment Location`, `Fulfillment - 3PL Request Rejected`, `Stock - Oversold (Negative)`, `Dispute - Chargeback Opened`, and `Order - Unfulfilled Past 48h`. Leaves `Order - International` **OFF** (too noisy if 50% of orders are global) and leaves `Return - Native Shopify Return Requested` **OFF** (handled in Loop/Redo).

**Smart Starter Subset (Top 10 Highest-Signal Switches for Most Stores):**
Start with ~8–12 switches, let them run for a week, tune out any noise, then flip on more:
1. `(TEST) Order - Bad Shipping Address`
2. `(TEST) Order - Missing Street Number`
3. `(TEST) Order - Missing Phone Number`
4. `(TEST) Order - Has Customer Note`
5. `(TEST) Order - High Fraud Risk`
6. `(TEST) Order - Wrong Fulfillment Location` (if using a 3PL)
7. `(TEST) Order - Unfulfilled Past 48h`
8. `(TEST) Product - Price Set to Zero`
9. `(TEST) Stock - Oversold (Negative)`
10. `(TEST) Dispute - Chargeback Opened`

#### Step 3 — Wire the chosen switches to THAT store's actual stack
Ask: *"Where should each type of alert land so the right person sees it without drowning everyone else?"*
You don't have to dump all 38 webhooks into one noisy channel. Split them cleanly by team and urgency:
- **Urgent CS / Pre-Dispatch Fixes** (bad address, missing street number, PO Box, email typo, customer note, fraud, chargeback) → **Instant ping** to Slack/Teams `#cs-alerts`, Grok Bot DM, or auto-created **Gorgias / Zendesk / Freshdesk** ticket.
- **Ops / Warehouse / Stock** (wrong location, split multi-location, 3PL rejected, missing tracking, oversold negative, unfulfilled past 48h) → **Instant ping** to `#ops-warehouse` or Grok Bot ops routine.
- **Merch / Marketing / Ads** (product drafted/archived while ads may be live, $0 price typo, back in stock, missing SKU/image/barcode) → **`#marketing-merch`** or **quiet daily digest**.
- **Low-urgency Awareness** (low stock <= 5, hit zero sold out, 3PL adjusted up/down, international, VIP high-value) → **Daily digest** or log-to-sheet (Lark Base / Airtable / Google Sheets) instead of instant pings.

---

## Plain-English Guide to All 38 `(TEST)` Workflows

### 1. Pre-Dispatch Order Catches (Fix Before the Label Prints)
| Workflow | File | What It Catches & Why It Prevents Tickets | Turn ON When… / Leave OFF When… |
|---|---|---|---|
| `(TEST) Order - Bad Shipping Address` | `flows/test-order-bad-shipping-address.flow` | Shopify address validation flags `WARNING` or `ERROR`. Stops RTS parcels before dispatch. | **ON** for almost every physical-goods store. |
| `(TEST) Order - Missing Street Number` | `flows/test-order-missing-street-number.flow` | `address1` has text but zero digits (`0`–`9`). Catches *"Main Street"* typos that Shopify validation sometimes misses. | **ON** for AU/US/UK/CA/EU stores where street numbers are standard. **OFF** if you ship heavily to regions without numbered streets. |
| `(TEST) Order - Missing Phone Number` | `flows/test-order-missing-phone-number.flow` | Blank shipping phone. Couriers & customs reject or delay international parcels without a phone. | **ON** if your 3PL/courier requires phone numbers. **OFF** if checkout already enforces required phone. |
| `(TEST) Order - Has Customer Note` | `flows/test-order-has-customer-note.flow` | Customer typed a checkout note (*"please change to size M"*, *"need by Friday"*). 3PLs almost never read order notes. | **ON** if checkout notes are enabled. **OFF** if you disabled checkout notes. |
| `(TEST) Order - PO Box or Parcel Locker` | `flows/test-order-po-box-or-parcel-locker.flow` | `PO Box`, `P.O. Box`, `Parcel Locker`, `Locked Bag`, or `GPO Box` in `address1`/`address2`. | **ON** if FedEx/UPS/DHL/couriers bounce PO Boxes. **OFF** if you ship via postal carriers (AusPost/USPS) that love PO Boxes. |
| `(TEST) Order - Email Typo at Checkout` | `flows/test-order-email-typo-at-checkout.flow` | Common typo domains (`@gamil.com`, `@gmial.com`, `@hotmial.com`, `.con`, etc.). Stops *"I never got my confirmation/tracking!"* tickets. | **ON** for every store — super low volume, pure gold when it fires. |
| `(TEST) Order - International (Non-AU)` | `flows/test-order-international-non-au.flow` | Shipping country != domestic code (default `AU`). | **ON** if international orders need manual customs/DDP/tariff checks. **OFF** if global shipping is high-volume and fully automated. |
| `(TEST) Order - Remote Territory (HI AK PR)` | `flows/test-order-remote-territory-hi-ak-pr.flow` | Ships to `HI, AK, PR, GU, VI, AS, MP` (customizable). Catches express-rate blowouts or courier exclusions. | **ON** if US shipping rates/carriers treat territories specially. **OFF** if you don't ship to the US or flat-rate covers it. |
| `(TEST) Order - Wrong Fulfillment Location` | `flows/test-order-wrong-fulfillment-location.flow` | Paid order routed away from primary 3PL (ignoring allowed digital locations & excluded tags). Prevents orders sitting unshipped at a retail/returns location. | **ON** if you have 2+ Shopify locations and 1 main warehouse/3PL. **OFF** for single-location stores. |
| `(TEST) Order - Split Multi-Location` | `flows/test-order-split-multi-location.flow` | Single order split across BOTH primary 3PL and another non-digital location. Prevents double shipping cost & confused split deliveries. | **ON** for multi-location stores that want to consolidate shipments. **OFF** for single-location stores. |
| `(TEST) Order - Duplicate Customer Order` | `flows/test-order-duplicate-customer-order.flow` | Same customer email placed >1 order within `24 hours`. Catches accidental double-charges or orders you can merge into one box. | **ON** for almost every store (adjust window if needed). |
| `(TEST) Order - Replacement or Reship Collision` | `flows/test-order-replacement-or-reship-collision.flow` | `$0` or `replacement`/`reship`/`exchange`/`x-redo` order created for an email that already has another order in the last `30 days`. Prevents two agents accidentally reshipping the same claim. | **ON** if CS or a returns app creates reship orders. **OFF** if you never issue free reships. |
| `(TEST) Order - Edited After Payment` | `flows/test-order-edited-after-payment.flow` | Post-payment transaction recorded on a `PAID`/`PARTIALLY_PAID` order (catches post-payment edits before 3PL picks the old SKU). | **ON** if your 3PL doesn't auto-sync order edits cleanly. |

### 2. Money, Fraud & Margin Protection
| Workflow | File | What It Catches & Why It Prevents Tickets | Turn ON When… / Leave OFF When… |
|---|---|---|---|
| `(TEST) Order - High Fraud Risk` | `flows/test-order-high-fraud-risk.flow` | Shopify risk recommendation is `CANCEL` or `INVESTIGATE`. Stops chargebacks before stock leaves the building. | **ON** for every store. |
| `(TEST) Order - High Value ($500+)` | `flows/test-order-high-value-500-plus.flow` | Paid order total `>= 500` (editable). Great for VIP white-glove check, signature-on-delivery, or extra fraud eyes. | **ON** (tune threshold to ~3× your AOV). Route to VIP/ops digest if frequent. |
| `(TEST) Order - Heavy Discount (40%+)` | `flows/test-order-heavy-discount-40-pct-plus.flow` | Total discount `>= 100` (editable) + sends `subtotal`, `total`, `discounts`, `discount_codes` so your bot can also check exact `%` off. Catches leaked influencer codes or accidental stacking on order #1. | **ON** if you run promo codes or automatic discounts. |
| `(TEST) Order - Large Refund or Cancel` | `flows/test-order-large-refund-or-cancel.flow` | Refund created `>= 200` (editable). Catches accidental double-refunds or restock mistakes. | **ON** for founder/finance visibility. |
| `(TEST) Order - Cancelled` | `flows/test-order-cancelled.flow` | Fires on *every* order cancellation (even without a large refund). Lets you confirm the 3PL actually stopped the pick. | **ON** if 3PL cancels need manual confirmation. **OFF** if cancellations are high-volume and auto-synced. |
| `(TEST) Dispute - Chargeback Opened` | `flows/test-dispute-chargeback-opened.flow` | Native Shopify Payments dispute/chargeback created. Starts evidence gathering immediately before the bank deadline. | **ON** for every store using Shopify Payments. |

### 3. Inventory & 3PL Stock Signals
| Workflow | File | What It Catches & Why It Prevents Tickets | Turn ON When… / Leave OFF When… |
|---|---|---|---|
| `(TEST) Stock - Oversold (Negative)` | `flows/test-stock-oversold-negative.flow` | Variant inventory drops `< 0` (`-1` or lower). **Emergency** — someone bought stock you don't have; reach out or restock immediately. | **ON** for every store. Separate from zero-stock on purpose! |
| `(TEST) Stock - Hit Zero (Sold Out)` | `flows/test-stock-hit-zero-sold-out.flow` | Variant transitions from `> 0` to `== 0`. Normal sold-out / reorder signal (also good for pausing SKU-specific ads). | **ON** (often best routed to a daily digest or `#inventory`). |
| `(TEST) Stock - Low Stock (5 or Less)` | `flows/test-stock-low-stock-5-or-less.flow` | Variant drops into `1..5` units (editable). Early reorder heads-up before stockout. | **ON** for hero SKUs / daily digest. **OFF** if you have 5,000 SKUs and low-stock pings would spam you. |
| `(TEST) Stock - Back In Stock` | `flows/test-stock-back-in-stock.flow` | Variant moves from `<= 0` back to `> 0`. Great trigger to unpause ads or fire back-in-stock EDMs. | **ON** for `#marketing-merch` or daily digest. |
| `(TEST) Stock - 3PL Location Adjusted Up` | `flows/test-stock-3pl-location-adjusted-up.flow` | Inventory increases for a variant at your 3PL location, sending `delta` + every location's current quantities (`location_levels`). Catches unexpected 3PL stock receipts or sync jumps. | **ON** if you audit 3PL stock adjustments (best logged to a sheet/digest). **OFF** for in-house stores. |
| `(TEST) Stock - 3PL Location Adjusted Down` | `flows/test-stock-3pl-location-adjusted-down.flow` | Inventory decreases for a variant at your 3PL location, sending `delta` + full `location_levels`. Catches shrink/damage write-offs or sudden 3PL sync drops. | **ON** if you audit 3PL write-offs (best logged/filtered by bot). **OFF** if order volume makes every sale too noisy. |

### 4. Catalog & Storefront Hygiene
| Workflow | File | What It Catches & Why It Prevents Tickets | Turn ON When… / Leave OFF When… |
|---|---|---|---|
| `(TEST) Product - Price Set to Zero` | `flows/test-product-price-set-to-zero.flow` | `ACTIVE` product has any variant priced `<= 0`. Stops a $0 typo from wiping out inventory in 10 minutes. | **ON** for every store (can optionally switch trigger in Flow UI to `Product updated` monitoring `Variant price`). |
| `(TEST) Product - Active Missing Details` | `flows/test-product-active-missing-details.flow` | `ACTIVE` product missing featured image, or any variant missing SKU, missing barcode, or priced `<= 0`. Stops broken 3PL SKU mapping on launch day. | **ON** for stores that frequently launch new SKUs. |
| `(TEST) Product - Oversell Setting Left On` | `flows/test-product-oversell-setting-left-on.flow` | `ACTIVE` product (not tagged `preorder` or `x-redo`) has `inventoryPolicy == CONTINUE` or `tracked == false`. Prevents accidental overselling after a preorder ends. | **ON** for every store that uses preorders or manual product setup. |
| `(TEST) Product - Drafted or Archived (Check Ads)` | `flows/test-product-drafted-or-archived-check-ads.flow` | Product moved to `DRAFT` or `ARCHIVED`. Alerts marketing immediately so active Meta/Google ads don't send paid traffic to a 404 page. | **ON** for every store running paid ads. |

### 5. Fulfillment, Delivery & Returns
| Workflow | File | What It Catches & Why It Prevents Tickets | Turn ON When… / Leave OFF When… |
|---|---|---|---|
| `(TEST) Order - Unfulfilled Past 48h` | `flows/test-order-unfulfilled-past-48h.flow` | Daily scheduled check (9am store time) for open paid unfulfilled orders older than `48 hours` (editable). Catches orders stuck in limbo before WISMO tickets flood in. | **ON** for every store (tune SLA to 24h / 48h / 72h). |
| `(TEST) Fulfillment - Hold Placed` | `flows/test-fulfillment-hold-placed.flow` | Fulfillment order placed on hold (with hold reasons & notes). Stops orders sitting silently on hold for weeks. | **ON** if you don't already have a live Hold Hook. |
| `(TEST) Fulfillment - 3PL Request Rejected` | `flows/test-fulfillment-3pl-request-rejected.flow` | 3PL / fulfillment service rejects a fulfillment request. Instant visibility when a warehouse refuses an order. | **ON** for every store using a Shopify-integrated 3PL. **OFF** for in-house packing. |
| `(TEST) Fulfillment - Partial Shipment` | `flows/test-fulfillment-partial-shipment.flow` | Fulfillment created while order is `PARTIALLY_FULFILLED`. Lets CS proactively notify the customer that Box 2 is coming separately. | **ON** if partial shipments happen and confuse customers. |
| `(TEST) Fulfillment - Missing Tracking Number` | `flows/test-fulfillment-missing-tracking-number.flow` | Fulfillment marked shipped with no tracking number. Stops *"my tracking link is blank"* tickets. Checks right when the fulfillment is created; if your 3PL backfills tracking later, add a Wait step (see the Again Tmrw note below). | **ON** for almost every store (exclude digital/pickup orders if needed). |
| `(TEST) Delivery - Attempted or Failed` | `flows/test-delivery-attempted-or-failed.flow` | Carrier posts `ATTEMPTED_DELIVERY` or `FAILURE`. Proactive CS outreach saves the parcel from returning to sender. | **ON** (or use alongside a unified Delivery Issue Hook). |
| `(TEST) Delivery - Ready For Pickup` | `flows/test-delivery-ready-for-pickup.flow` | Carrier posts `READY_FOR_PICKUP`. Friendly nudge before the post office sends it back after 7–10 days. | **ON** if RTS-from-post-office is a real cost for you. |
| `(TEST) Delivery - Carrier Delayed` | `flows/test-delivery-carrier-delayed.flow` | Carrier posts `DELAYED`. Lets CS get ahead of WISMO emails during peak season or weather delays. | **ON** (route to daily digest during BFCM/peak). |
| `(TEST) Return - Native Shopify Return Requested` | `flows/test-return-native-shopify-return-requested.flow` | Customer submits a native Shopify self-serve return request. | **ON** if using native Shopify returns. **OFF** if using Redo, Loop, or ReturnGO. |

---

## Quick Plug-and-Play Setup Steps

1. **Customize for the target store** (copy `store-config.example.json` → `store-config.json`, which is `.gitignore`'d, then run `python3 customize_kit.py --config store-config.json --out ready-to-import`):
   - Set `store_handle` / `shopify_flow_app_url` (e.g. `https://admin.shopify.com/store/<handle>/apps/flow`) so every generated webhook payload includes the store handle, Shopify Admin base URL, and Flow app URL for instant context.
   - Replace `REPLACE_WITH_WEBHOOK_SECRET` with the store's real Bearer token inside `store-config.json` (stays local via `.gitignore` — never committed to GitHub!).
   - Point each workflow's `url` to the right webhook endpoint (Orders/CS vs Ops/Warehouse vs Merch/Marketing).
   - Swap location names (`Future Warehouse China`, `Digital Redo`), country code (`AU`), timezone (`Australia/Melbourne`), and thresholds (`48 hours`, `500`, `200`, `100`, `5`).
   - `customize_kit.py` automatically recomputes the 64-char SHA-256 prefix on each modified `.flow` file in `ready-to-import/`.
2. **Import into [Shopify Flow](https://apps.shopify.com/flow):** Install Shopify Flow if needed, open **Shopify Admin → Apps → Flow → Import** (or your exact `shopify_flow_app_url` via the **Chrome computer-use extension** — see [`CHROME-SETUP.md`](CHROME-SETUP.md) for pop-ups & multi-store verification), and upload the `.flow` files from `ready-to-import/`. Every single one lands safely as **Inactive (Draft)**.
3. **Double-check & flip switches one by one:** Check the imported list against `ready-to-import/install-checklist.json`, open each workflow you chose in Step 2 to confirm the condition + webhook URL, run 1 test ping, and hit **Turn on workflow**.

Want to build brand-new custom workflows from scratch or understand every Shopify Flow schema quirk we ran into? Open **`HOW-TO-BUILD-FLOWS.md`** next.

---

## Again Tmrw Store-Specific Custom Change: Missing Tracking Number Now Waits 48 Hours (20 Dec 2026)

The kit above is the generic starter pack. On the original store, `again tmrw` (`againtmrw.com`, `0j73kz-uh.myshopify.com`), one workflow was changed by hand in Shopify Flow after import. Keep this in mind before re-importing or rebuilding it.

- **Workflow updated (20 Dec 2026):** Renamed from `(TEST) Fulfillment - Missing Tracking Number` to **`Missing Tracking Number - 48h Wait + Re-check`**. Status: **Active**.
- **New Flow chain:** `Fulfillment created` → `Wait for 2 days` (48 hours) → Condition `Tracking info number is not empty and exists.` → **False** branch → `Send HTTP request` to **Delivery & Fulfillment Hook** (unchanged).
- **Unique circumstances that required this custom change:**
- **Future Global 3PL two-step fulfillment:** `Future Warehouse China` (Future Global) marks orders fulfilled in Shopify immediately with empty `trackingInfo: []` while the parcel ships from Shanghai to the destination country. It backfills the local destination-country carrier tracking number later, and sends the customer the shipping update email in that same minute (no blank-tracking email goes out initially).
- **271-order audit (15 Nov – 20 Dec 2026):** 264 of 267 tracked `Future Warehouse China` fulfillments started with blank tracking, and 100% received local carrier tracking within 40.3 hours.
  - AU / AusPost (224 orders): median 0.9h, max 40.3h.
  - UK / Royal Mail (13 orders): median 0.6h, max 1.5h.
  - US / GOFO, SwiftX, USPS (28 orders): median 10.3h, typically 8–11 PM Bangkok, max 28.7h.
  - NZ / Aramex NZ: 6.7–26.3h.
- **Published 3PL SLA:** https://futurefulfilment.com/global does not publish per-country tracking attachment windows, only its Shanghai dispatch window: "Orders leave our Shanghai facility within 24 - 48 hours, land in the destination country, clear customs, and are delivered by one of our trusted local courier partners."
- **Why 48 hours (2 days):** Firing straight on `Fulfillment created` with no wait produced ~99% false positives on normal Future Global fulfillments. A 48-hour Wait + re-check lines up with both the published 24–48h dispatch SLA and the real order data (max observed 40.3h), so only genuine stuck / missing-tracking cases raise an alert.
- **Companion `x-redo` / `Shop Location` filter:** `x-redo` Checkout+ return protection also auto-fulfills on `Shop Location` with empty `trackingInfo: []`. That noise is filtered silently inside **Delivery & Fulfillment Hook** (`shopify-delivery-problem-ping`).
- **Note:** `flows/test-fulfillment-missing-tracking-number.flow` in this kit is still the original template (no Wait step). The 48-hour Wait + re-check lives only in the live workflow in Shopify Flow on `again tmrw`. Full alert context: [`WEBHOOK-CONTEXT.md`](WEBHOOK-CONTEXT.md), Section 5.
