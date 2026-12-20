# Again Tmrw: Shopify Flow Webhook Context Guide

> Read this whenever a Shopify Flow webhook alert arrives. It explains what each alert means, why it matters to Again Tmrw, who owns the next step, and which alerts to keep quiet.
> Source of truth for names, `hook` keys and triggers: `manifest.json` + the 38 `.flow` files in the Shopify Flow kit. Kit has 38 `(TEST)` workflows: **34 active**, **4 kept OFF**.

---

## 1. Store & Stack Snapshot (Again Tmrw)

- **Store:** `again tmrw` (`againtmrw.com`, `0j73kz-uh.myshopify.com`). Report every time in **Asia/Bangkok (UTC+7)**. Currency AUD; home country AU.
- **Locations:**
  - `Future Warehouse China`: primary 3PL (Future Global), ID `94872731863`. Normal orders ship from here.
  - `Shop Location`: ID `94276387031`. `x-redo` exchange orders route here. **That is expected, not a problem.**
  - `Digital Redo`: ID `95251300567`. Virtual/digital coverage for Redo.
  - `Punt Road Returns`: ID `96895533271`. Returns location.
- **Returns:** Redo. Native Shopify returns are not used.
- **Helpdesk:** Gorgias (read-only).
- **Standing rule: strictly read-only.** Every webhook alert only notifies Cal, with the context, admin/tracking links and Bangkok time. It never edits, cancels, refunds, holds or fulfils Shopify orders, never changes stock or products, and never messages customers. Any customer contact or Lark message to Future Global needs Cal's approval first.

### The 4 Grok Bot webhook routines

| Routine | Routine slug | Kit channel |
|---|---|---|
| Orders, Refunds & Disputes Hook | `shopify-order-paid-ping` | `orders_returns_disputes` |
| Products & Stock Hook | `product-status-hook` | `products_and_stock` |
| Delivery & Fulfillment Hook | `shopify-delivery-problem-ping` | `delivery_and_3pl` |
| Fulfillment Hold Hook | `shopify-order-on-hold-ping` | `holds` |

---

## 2. Noise-Filter & Dedupe Rules (Keep Alerts High-Signal)

- **Dedupe by `hook + id`** (order, product/variant, fulfillment or dispute ID). Shopify retries of the same alert stay silent, but two different alerts on the same order (e.g. missing phone *and* PO box) both still notify.
- **Routine `$0` `x-redo` / `redo` exchanges are ignored** on `order_heavy_discount`, `order_replacement_reship_collision` and `order_wrong_fulfillment_location`. `Shop Location` is normal for `x-redo`.
- **`stock_low_warning` is one-shot:** notify only when a variant crosses from `> 5` down to `<= 5` (compare `inventory_quantity_prior` with `inventory_quantity`). Later moves inside 1–5 stay quiet.
- **`order_unfulfilled_past_48h` stays silent when the `orders` list is empty.**
- **`fulfillment_missing_tracking` only fires after the 48-hour Wait + re-check** (since 20 Dec 2026). Blank tracking right when a `Future Warehouse China` fulfillment is created is normal for Future Global and is not alerted. `x-redo` Checkout+ auto-fulfillments on `Shop Location` with empty tracking are filtered silently inside `shopify-delivery-problem-ping`. See Section 5.
- **Payloads with no `hook` key:** 4 kit flows send no `hook` field. Work out which flow fired from the payload:
  - Order payload (`order_id`, `address_check`, `phone`, `items`, `fulfillment_orders`): `address_check` = `WARNING`/`ERROR` means **(TEST) Order - Bad Shipping Address**; empty/missing `phone` means **(TEST) Order - Missing Phone Number**. These three flows send an **identical** body, so if neither applies, the alert is most likely **(TEST) Order - High Fraud Risk**. Check the order's risk recommendation in Shopify (read-only) to confirm. If the address is fine, a phone is present and risk is low, it's the older **New Order Hook** ping for a normal paid order.
  - Delivery payload (`status`, `message`, `happened_at`, `order_name`, `tracking`) with `status` = `DELAYED`: **(TEST) Delivery - Carrier Delayed**.
  - For dedupe, use the flow name in place of the missing `hook` value.

---

## 3. All 34 Active `(TEST)` Hooks, Grouped by the 4 Grok Bot Webhook Routines

### 3a. Orders, Refunds & Disputes Hook (`shopify-order-paid-ping`): 19 active

**1. `hook`: none sent (see Section 2). Flow: `(TEST) Order - Bad Shipping Address`.** Trigger: Order paid. Condition: address validation `WARNING` or `ERROR`.
- **Why it matters:** Shopify thinks the address is wrong or incomplete. If it ships as-is, the parcel can be delayed, returned to sender, or stuck at Future Global, which costs reship postage and a WISMO ticket.
- **Next owner:** Customer Support (Team) to confirm the address with the customer (Cal approves any outreach).

**2. `hook`: none sent (see Section 2). Flow: `(TEST) Order - Missing Phone Number`.** Trigger: Order paid. Condition: shipping phone empty.
- **Why it matters:** Carriers use the phone for delivery attempts, customs and pickup notices. Without it, failed deliveries and RTS go up, and CS can't reach the customer quickly.
- **Next owner:** Customer Support (Team).

**3. `hook`: none sent (see Section 2). Flow: `(TEST) Order - High Fraud Risk`.** Trigger: Order paid. Condition: risk recommendation `CANCEL` or `INVESTIGATE`.
- **Why it matters:** Catches likely fraud before Future Global ships the stock. A shipped fraudulent order usually becomes a chargeback: lost goods, lost revenue and a dispute fee.
- **Next owner:** Shopify (Team).

**4. `hook`: `order_missing_street_number`. Flow: `(TEST) Order - Missing Street Number`.** Trigger: Order paid. Condition: `address1` is not empty but has no digits.
- **Why it matters:** A street name with no house number can't be delivered. Future Global can put the order on an invisible `on_hold` that nobody sees until the customer asks where it is. Fixing it early keeps the order moving.
- **Next owner:** Customer Support (Team). Lark (Team) only if a Future Global Lark check is needed.

**5. `hook`: `order_po_box_or_parcel_locker`. Flow: `(TEST) Order - PO Box or Parcel Locker`.** Trigger: Order paid.
- **Why it matters:** The address is a PO Box, P.O. Box, Parcel Locker, Locked Bag or GPO Box. Some courier services won't deliver there, so the parcel bounces or stalls and has to be reshipped.
- **Next owner:** Customer Support (Team).

**6. `hook`: `order_remote_territory`. Flow: `(TEST) Order - Remote Territory (HI AK PR)`.** Trigger: Order paid. Condition: HI, AK, PR, GU, VI, AS, MP.
- **Why it matters:** These remote US destinations have different rates, transit times and customs handling. The customer may face surprise delays or duties, which leads to complaints and refunds.
- **Next owner:** Customer Support (Team).

**7. `hook`: `order_email_typo`. Flow: `(TEST) Order - Email Typo at Checkout`.** Trigger: Order paid. Condition: common domain typos (`@gamil.com`, `@gmial.com`, `@hotmial.com`, `.con`, etc.).
- **Why it matters:** A mistyped email means the customer never gets the order confirmation, shipping/tracking emails or gift card. Spotting it early saves a "where's my order" ticket and a lost gift card.
- **Next owner:** Customer Support (Team).

**8. `hook`: `order_has_customer_note`. Flow: `(TEST) Order - Has Customer Note`.** Trigger: Order paid. Condition: checkout note not empty.
- **Why it matters:** The 3PL doesn't read checkout notes. Gift messages, delivery instructions or change requests get missed unless someone reads them before dispatch.
- **Next owner:** Customer Support (Team).

**9. `hook`: `order_high_value`. Flow: `(TEST) Order - High Value ($500+)`.** Trigger: Order paid. Condition: total `>= 500`.
- **Why it matters:** A big order deserves a quick sanity check (address, fraud, stock) before dispatch. A mistake on a $500+ order costs far more in refunds, reships or chargebacks.
- **Next owner:** Shopify (Team).

**10. `hook`: `order_heavy_discount`. Flow: `(TEST) Order - Heavy Discount (40%+)`.** Trigger: Order paid. Condition: total discounts `>= 100`; payload includes `subtotal`, `total`, `discounts`, `discount_codes`.
- **Why it matters:** Catches leaked or stacked promo codes and pricing mistakes that quietly eat margin. Work out the real % off from `discounts` / `subtotal`. Ignore routine `$0` `x-redo` exchanges.
- **Next owner:** Shopify (Team).

**11. `hook`: `order_duplicate_customer`. Flow: `(TEST) Order - Duplicate Customer Order`.** Trigger: Order paid. Condition: same customer email ordered again within 24h.
- **Why it matters:** Usually an accidental double checkout. Catching it before dispatch lets CS merge the orders into one box or cancel the duplicate, which saves double shipping and a refund.
- **Next owner:** Customer Support (Team).

**12. `hook`: `order_replacement_reship_collision`. Flow: `(TEST) Order - Replacement or Reship Collision`.** Trigger: Order created. Condition: a `$0` or replacement/reship/exchange/`x-redo` order for an email that has another order in the last 30 days.
- **Why it matters:** Stops two agents, or an agent and Redo, from reshipping the same claim, which would send free stock twice. Ignore routine `$0` `x-redo` exchanges.
- **Next owner:** Customer Support (Team).

**13. `hook`: `order_wrong_fulfillment_location`. Flow: `(TEST) Order - Wrong Fulfillment Location`.** Trigger: Order paid. Condition: a fulfillment order is routed away from `Future Warehouse China` (allowed digital locations and excluded tags ignored).
- **Why it matters:** An order sitting at `Shop Location` or `Punt Road Returns` won't be picked by Future Global and can sit unshipped for days. Ignore `x-redo` orders, which normally route to `Shop Location`.
- **Next owner:** Supply (Team).

**14. `hook`: `order_split_multi_location`. Flow: `(TEST) Order - Split Multi-Location`.** Trigger: Order paid. Condition: one order split across `Future Warehouse China` and another non-Redo location (`x-redo` excluded).
- **Why it matters:** The customer gets two parcels, shipping is paid twice, and they may think part of the order is missing. Consolidating before dispatch avoids that.
- **Next owner:** Supply (Team).

**15. `hook`: `order_edited_after_payment`. Flow: `(TEST) Order - Edited After Payment`.** Trigger: Order transaction created. Condition: post-payment transaction on a `PAID`/`PARTIALLY_PAID` order.
- **Why it matters:** A size, item or address change made after payment may not reach Future Global, so they could pick the old SKU or ship to the old address. Checking before dispatch avoids a wrong-item return.
- **Next owner:** Supply (Team).

**16. `hook`: `order_unfulfilled_past_48h`. Flow: `(TEST) Order - Unfulfilled Past 48h`.** Trigger: Scheduled time (daily). Payload: `checked_at`, `orders`.
- **Why it matters:** Paid orders still unfulfilled after 48h are stuck somewhere (hold, 3PL miss, routing error). Finding them early prevents a wave of WISMO tickets. **Stay silent if `orders` is empty.**
- **Next owner:** Supply (Team). Lark (Team) only if a Future Global Lark check is needed.

**17. `hook`: `order_cancelled`. Flow: `(TEST) Order - Cancelled`.** Trigger: Order cancelled.
- **Why it matters:** A cancellation has to actually stop the pick at Future Global. If the 3PL still ships it, the stock is lost and the refund has already gone out.
- **Next owner:** Supply (Team). Lark (Team) only if a Cal-approved Future Global check is needed.

**18. `hook`: `order_large_refund_or_cancel`. Flow: `(TEST) Order - Large Refund or Cancel`.** Trigger: Refund created. Condition: refund `>= 200`.
- **Why it matters:** Flags large refunds for founder visibility, including accidental double refunds or wrong-amount refunds, so mistakes get caught while they can still be fixed.
- **Next owner:** Shopify (Team).

**19. `hook`: `dispute_chargeback_opened`. Flow: `(TEST) Dispute - Chargeback Opened`.** Trigger: Dispute created. Payload includes `reason`, `amount`, `evidence_due_by`.
- **Why it matters:** Starts evidence gathering straight away, before the bank deadline. On **#11235** (Brooke Siemsen, marked fraud, $132.89 + $25 fee = $157.89) Gorgias auto-closed the chargeback ticket and nobody dealt with it at first. This alert makes sure a dispute is never missed like that.
- **Next owner:** Shopify (Team).

### 3b. Products & Stock Hook (`product-status-hook`): 8 active

**20. `hook`: `product_active_missing_details`. Flow: `(TEST) Product - Active Missing Details`.** Trigger: Product status updated. Condition: `ACTIVE` product missing a featured image, or any variant missing a SKU or barcode, or priced `<= 0`.
- **Why it matters:** A live product with no image looks broken on the storefront. A missing SKU or barcode breaks Future Global's SKU mapping, so orders can't be picked correctly. Worst on launch day.
- **Next owner:** Shopify (Team). Supply (Team) for SKU/barcode mapping.

**21. `hook`: `product_price_set_to_zero`. Flow: `(TEST) Product - Price Set to Zero`.** Trigger: Product status updated. Condition: `ACTIVE` product with any variant priced `<= 0`.
- **Why it matters:** A $0 price typo lets customers take stock for free, and it can drain inventory within minutes before anyone notices.
- **Next owner:** Shopify (Team).

**22. `hook`: `product_oversell_setting_left_on`. Flow: `(TEST) Product - Oversell Setting Left On`.** Trigger: Product status updated. Condition: `ACTIVE` product not tagged `preorder`/`x-redo` with `inventoryPolicy == CONTINUE` or `tracked == false`.
- **Why it matters:** "Continue selling when out of stock" left on after a preorder ends lets customers buy stock that doesn't exist. That means refunds and apology emails, like the Two Timer Tee oversell refund in ticket **296821534**.
- **Next owner:** Shopify (Team).

**23. `hook`: `product_drafted_or_archived`. Flow: `(TEST) Product - Drafted or Archived (Check Ads)`.** Trigger: Product status updated. Condition: status `DRAFT` or `ARCHIVED`.
- **Why it matters:** If a product is pulled while Meta/TikTok ads or links still point to it, paid traffic lands on a 404 or unavailable page. That wastes ad spend and loses sales.
- **Next owner:** Shopify (Team).

**24. `hook`: `stock_oversold_negative`. Flow: `(TEST) Stock - Oversold (Negative)`.** Trigger: Product variant inventory quantity changed. Condition: inventory `< 0`.
- **Why it matters:** **Emergency.** Someone bought stock we don't have. CS has to contact the customer or Supply has to find stock fast, or it turns into a refund and a bad review.
- **Next owner:** Supply (Team), with Customer Support (Team) for customer outreach.

**25. `hook`: `stock_hit_zero_sold_out`. Flow: `(TEST) Stock - Hit Zero (Sold Out)`.** Trigger: Product variant inventory quantity changed. Condition: from `> 0` to `0`.
- **Why it matters:** A normal sold-out signal. It prompts a reorder decision and lets the team pause SKU-specific ads so spend doesn't go to an item nobody can buy.
- **Next owner:** Supply (Team).

**26. `hook`: `stock_low_warning`. Flow: `(TEST) Stock - Low Stock (5 or Less)`.** Trigger: Product variant inventory quantity changed. Condition: inventory `<= 5` and `> 0`.
- **Why it matters:** Early heads-up to reorder or plan a restock before a hero size sells out. **One-shot only:** notify when it crosses from `> 5` down to `<= 5`.
- **Next owner:** Supply (Team).

**27. `hook`: `stock_back_in_stock`. Flow: `(TEST) Stock - Back In Stock`.** Trigger: Product variant inventory quantity changed. Condition: from `<= 0` to `> 0`.
- **Why it matters:** A restock is the moment to turn ads back on, send back-in-stock emails, and follow up with customers who asked about restocks.
- **Next owner:** Supply (Team), with Shopify (Team) for ads/storefront.

### 3c. Delivery & Fulfillment Hook (`shopify-delivery-problem-ping`): 6 active

**28. `hook`: `delivery_attempted_or_failed`. Flow: `(TEST) Delivery - Attempted or Failed`.** Trigger: Fulfillment event created. Condition: `ATTEMPTED_DELIVERY` or `FAILURE`.
- **Why it matters:** The carrier couldn't deliver. Contacting the customer quickly to fix the address or arrange redelivery can save the parcel from returning to sender.
- **Next owner:** Customer Support (Team).

**29. `hook`: `delivery_ready_for_pickup`. Flow: `(TEST) Delivery - Ready For Pickup`.** Trigger: Fulfillment event created. Condition: `READY_FOR_PICKUP`.
- **Why it matters:** The parcel is waiting at a pickup point or post office. A friendly nudge gets it collected before AusPost sends unclaimed parcels back to sender (usually after about 7–10 days).
- **Next owner:** Customer Support (Team).

**30. `hook`: none sent (see Section 2). Flow: `(TEST) Delivery - Carrier Delayed`.** Trigger: Fulfillment event created. Condition: `DELAYED`.
- **Why it matters:** The carrier reported a delay. Knowing first lets CS get ahead of "where is my order" emails, especially in peak season or bad weather.
- **Next owner:** Customer Support (Team).

**31. `hook`: `fulfillment_3pl_request_rejected`. Flow: `(TEST) Fulfillment - 3PL Request Rejected`.** Trigger: Fulfillment order fulfillment request rejected.
- **Why it matters:** Future Global refused the fulfillment request (e.g. stock, address or SKU problem). The order won't ship until someone fixes the cause.
- **Next owner:** Supply (Team). Lark (Team) only if a Future Global Lark check is needed.

**32. `hook`: `fulfillment_partial_shipment`. Flow: `(TEST) Fulfillment - Partial Shipment`.** Trigger: Fulfillment created. Condition: order `PARTIALLY_FULFILLED`.
- **Why it matters:** Only part of the order shipped. The customer may think items are missing, so a proactive note that the rest is coming separately prevents a ticket. Also check the remaining items aren't stuck.
- **Next owner:** Customer Support (Team), with Supply (Team) if the rest is stuck.

**33. `hook`: `fulfillment_missing_tracking`. Flow: `Missing Tracking Number - 48h Wait + Re-check`** (renamed on 20 Dec 2026 from `(TEST) Fulfillment - Missing Tracking Number`; custom change, see Section 5). Trigger: Fulfillment created. Chain: `Fulfillment created` → `Wait for 2 days` (48 hours) → Condition `Tracking info number is not empty and exists.` → **False** branch → `Send HTTP request` to **Delivery & Fulfillment Hook** (unchanged). So it only alerts when tracking is **still** missing 48 hours after the fulfillment was created.
- **Why it matters:** A fulfillment that still has no tracking number after 48 hours has missed Future Global's normal backfill window (max observed 40.3h), so it is likely stuck or never really left. Normal Future Global fulfillments start blank and get local carrier tracking later, so blank tracking at creation is not an issue on its own.
- **Next owner:** Supply (Team).

### 3d. Fulfillment Hold Hook (`shopify-order-on-hold-ping`): 1 active

**34. `hook`: `fulfillment_hold_placed`. Flow: `(TEST) Fulfillment - Hold Placed`.** Trigger: Fulfillment order placed on hold. Payload: `hold_reasons`, `reason`, `notes`, `location`.
- **Why it matters:** A held fulfillment order stops shipping, and some holds (e.g. Future Global address holds) are easy to miss, so orders can sit for weeks. Translate the hold reason into plain English and say who should act.
- **Next owner:** Customer Support (Team) for address/customer holds. Supply (Team) for stock/3PL holds. Lark (Team) only if a Future Global Lark check is needed.

---

## 4. 4 Workflows Kept OFF (and Why)

| Flow | `hook` | Why OFF |
|---|---|---|
| `(TEST) Stock - 3PL Location Adjusted Down` | `stock_3pl_location_adjusted_down` | Fires on every normal sale at `Future Warehouse China`, so it would be constant noise. |
| `(TEST) Stock - 3PL Location Adjusted Up` | `stock_3pl_location_adjusted_up` | Shopify Flow's `Inventory quantity changed` trigger can't tell a **manual** adjustment from normal Future Global 3PL syncs or cancel restocks. Cal wants this only for manual adjustments, so it stays OFF. |
| `(TEST) Order - International (Non-AU)` | `order_international_non_au` | US/UK orders are normal daily orders, not exceptions. |
| `(TEST) Return - Native Shopify Return Requested` | `return_native_shopify_requested` | Again Tmrw uses Redo; native Shopify returns are unused. |

If any of these four ever sends an alert, mention that the flow was meant to stay OFF rather than treating it as a normal issue.

---

## 5. Custom Change: Missing Tracking Number Now Waits 48 Hours Before Re-checking (20 Dec 2026)

- **Workflow updated (20 Dec 2026):** Renamed from `(TEST) Fulfillment - Missing Tracking Number` to **`Missing Tracking Number - 48h Wait + Re-check`** on `again tmrw` (`againtmrw.com`, `0j73kz-uh.myshopify.com`). Status: **Active**.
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
- **Note:** The kit file `flows/test-fulfillment-missing-tracking-number.flow` is still the original template (no Wait step). The 48-hour Wait + re-check was added by hand in the Shopify Flow editor on `again tmrw`.
