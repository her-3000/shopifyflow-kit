# How to Build Shopify Flow `.flow` Files From Scratch (Engineering Playbook)

This is the complete technical playbook behind how all 38 workflows in `flows/` were built, verified, and imported into Shopify Flow with **zero UI clicking and zero validation errors**.

Use this whenever you (or Grok Bot) want to customize an existing `.flow` file or build brand-new custom workflows from scratch.

---

## 1. The Exact `.flow` File Format

A Shopify Flow export/import file (`.flow`) is a **single UTF-8 line** with two parts separated by the first colon (`:`):

```text
<64-char-lowercase-hex-sha256>:<compact-json>
```

- The JSON must be serialized cleanly (compact `separators=(',', ':')`).
- The 64-character hex prefix is `hashlib.sha256(json_str.encode("utf-8")).hexdigest()`.
- **Important:** Shopify Flow's importer validates the JSON schema strictly — if a `task_id`, `value_type`, operator, or required trigger config is wrong, the modal's **Import** button stays disabled.

### Top-Level JSON Skeleton

```json
{
  "__metadata": { "version": 0.1 },
  "root": {
    "steps": [ /* TRIGGER, optional ACTION/CONDITION steps, final ACTION */ ],
    "links": [
      { "from_step_id": "<trigger_id>", "from_port_id": "output", "to_step_id": "<cond_id>", "to_port_id": "input" },
      { "from_step_id": "<cond_id>", "from_port_id": "true", "to_step_id": "<http_id>", "to_port_id": "input" }
    ],
    "patched_fields": [],
    "variables": [],
    "note": null,
    "vertical_layout_enabled": true,
    "workflow_name": "(TEST) Order - Example Hook"
  }
}
```

- Every `step_id` and condition `uuid` should be a unique 26-character ULID-style string (e.g. `01MK3000000000000000020001`).
- Condition steps have two outgoing ports: `"true"` and `"false"`. Triggers and actions use `"output"` → `"input"`.

---

## 2. Reusable Python Generator & Checksum Helper

```python
import hashlib, json, pathlib

def save_flow(path: str, workflow_name: str, steps: list, links: list) -> None:
    doc = {
        "__metadata": {"version": 0.1},
        "root": {
            "steps": steps,
            "links": links,
            "patched_fields": [],
            "variables": [],
            "note": None,
            "vertical_layout_enabled": True,
            "workflow_name": workflow_name,
        },
    }
    body = json.dumps(doc, separators=(",", ":"))
    sig = hashlib.sha256(body.encode("utf-8")).hexdigest()
    pathlib.Path(path).write_text(f"{sig}:{body}", encoding="utf-8")

def customize_existing_flow(src_path: str, dst_path: str, replacements: dict[str, str]) -> None:
    raw = pathlib.Path(src_path).read_text("utf-8")
    _, body = raw.split(":", 1)
    for old, new in replacements.items():
        body = body.replace(old, new)
    # Validate JSON before writing
    doc = json.loads(body)
    clean_body = json.dumps(doc, separators=(",", ":"))
    sig = hashlib.sha256(clean_body.encode("utf-8")).hexdigest()
    pathlib.Path(dst_path).write_text(f"{sig}:{clean_body}", encoding="utf-8")
```

---

## 3. Verified Shopify Flow Trigger `task_id`s (All Tested Live)

Every trigger below was imported and verified in Shopify Flow with **zero validation errors**:

| Human Trigger Name | Verified `task_id` | `task_version` | Key Root Liquid / Condition Variables |
|---|---|---|---|
| Order paid | `shopify::admin::order_paid` | `"0.1"` | `order` |
| Order created | `shopify::admin::order_created` | `"0.1"` | `order` |
| Order cancelled | `shopify::admin::order_cancelled` | `"0.1"` | `order` |
| Order transaction created | `shopify::admin::order_transaction_created` | `"0.1"` | `order`, `transaction` |
| Refund created | `shopify::admin::refund_created` | `"0.1"` | `refund`, `order` |
| Fulfillment created | `shopify::admin::fulfillment_created` | `"0.1"` | `fulfillment`, `order` |
| Fulfillment event created | `shopify::admin::fulfillment_event_created` | `"0.1"` | `fulfillmentEvent`, `fulfillment`, `order` |
| Fulfillment order placed on hold | `shopify::admin::fulfillment_order_placed_on_hold` | `"0.1"` | `fulfillmentOrder` |
| Fulfillment order fulfillment request rejected | `shopify::admin::fulfillment_order_fulfillment_request_rejected` | `"0.1"` | `fulfillmentOrder` |
| Product status updated | `shopify::admin::product_status_updated` | `"0.1"` | `product` |
| Product variant inventory quantity changed | `shopify::admin::inventory_quantity_changed` | `"0.1"` | `product`, `productVariant`, `inventoryQuantityPrior` |
| Dispute created (Shopify Payments) | `shopify::admin::dispute_created` | `"0.1"` | `dispute` |
| Return requested (native self-serve) | `shopify::admin::return_requested` | `"0.1"` | `return` |
| Scheduled time | `shopify::flow::scheduled_time` | `"0.1"` | `scheduledAt` (requires `recurrence` config field) |

### `Scheduled time` Trigger Config Example
```json
{
  "config_field_id": "recurrence",
  "value": "[\"DTSTART;TZID=Australia/Melbourne:20261221T090000\\nRRULE:FREQ=DAILY;INTERVAL=1;WKST=MO\"]"
}
```

---

## 4. Verified Action Schemas

### A. `Send HTTP request` (`shopify::flow::send_http`, `task_version: "2.0"`)
```json
{
  "step_id": "01ACT000000000000000000001",
  "step_position": [0, 440],
  "config_field_values": [
    { "config_field_id": "method", "value": "POST" },
    { "config_field_id": "url", "value": "https://your-webhook-url.example/endpoint" },
    { "config_field_id": "headers", "value": "[[\"Content-Type\",\"application/json\"],[\"Authorization\",\"Bearer REPLACE_WITH_WEBHOOK_SECRET\"]]" },
    { "config_field_id": "body", "value": "{\"order_name\": {{order.name | json}}}" },
    { "config_field_id": "on_client_error", "value": "fail" },
    { "config_field_id": "on_server_error", "value": "retry" }
  ],
  "task_id": "shopify::flow::send_http",
  "task_version": "2.0",
  "task_type": "ACTION",
  "description": null,
  "note": null,
  "name": "Send HTTP request"
}
```
Always use Liquid `| json` filter inside JSON bodies so quotes, newlines, and special characters in customer notes or addresses never break JSON parsing!

### B. `Get order data` (`shopify::flow::fetch::orders`, `task_version: "v1"`)
```json
{
  "step_id": "01FET000000000000000000001",
  "step_position": [0, 200],
  "config_field_values": [
    { "config_field_id": "sort_by", "value": "{\"sortKey\":\"CREATED_AT\",\"order\":\"DESCENDING\"}" },
    { "config_field_id": "max_root_records", "value": "10" },
    { "config_field_id": "query", "value": "email:{{order.email}} created_at:>='{{ order.createdAt | date_minus: '24 hours' }}'" }
  ],
  "task_id": "shopify::flow::fetch::orders",
  "task_version": "v1",
  "task_type": "ACTION",
  "description": null,
  "note": null,
  "name": "Get order data"
}
```
Output list variable is automatically named `getOrderData`.

---

## 5. How Shopify Flow Condition ASTs Work (`shopify::flow::condition`)

The `condition` config field holds a **JSON-encoded string** representing a tree of 3 node types:

1. **`LogicalExpression`** — binary tree with `operator`: `"AND"` or `"OR"`, `lhs`, and optional `rhs`. (For 3+ checks, nest `LogicalExpression` nodes cleanly and set `parent_uuid` on every child!)
2. **`Comparison`** — compares `lhs` (`EnvironmentValue`) against `rhs` (`LiteralValue` or another `EnvironmentValue`).
   - Verified operators: `"=="`, `"!="`, `">"`, `"<"`, `">="`, `"<="`, `"include?"`, `"not_include?"`, `"empty_or_nil?"`, `"not_empty_and_not_nil?"`.
   - Verified `value_type` strings:
     - Scalars: `EnvironmentScalarDefinition:String`, `EnvironmentScalarDefinition:Int`, `EnvironmentScalarDefinition:Decimal`, `EnvironmentScalarDefinition:Money`, `EnvironmentScalarDefinition:ID`, `EnvironmentScalarDefinition:Boolean`
     - Enums: `EnvironmentEnumDefinition:CountryCode`, `EnvironmentEnumDefinition:ProductStatus`, `EnvironmentEnumDefinition:ProductVariantInventoryPolicy`, `EnvironmentEnumDefinition:FulfillmentEventStatus`, `EnvironmentEnumDefinition:MailingAddressValidationResult`, `EnvironmentEnumDefinition:OrderRiskRecommendationResult`, `EnvironmentEnumDefinition:OrderDisplayFinancialStatus`, `EnvironmentEnumDefinition:OrderDisplayFulfillmentStatus`
3. **`ArrayExpression`** — loops over a list (`array_path` like `order.tags`, `order.fulfillmentOrders`, `product.variants`, `getOrderData`, `fulfillment.trackingInfo`, `productVariant.inventoryItem.inventoryLevels`) with `array_item_key` (e.g. `tags_item`), `operator`: `"ANY"`, `"NONE"`, or `"ALL"`, and nested `operation`.

**Pro Trick (Zero-Count List Check):** After `Get order data`, you don't even need a separate `Count` step!
- To check *"any results found"*: `ArrayExpression(ANY)` on `getOrderData` where `getOrderData_item.name != ""`.
- To check *"another order exists besides this one"* (for Duplicate Order or Reship Collision): `ArrayExpression(ANY)` on `getOrderData` where `getOrderData_item.id != order.id` (comparing two `EnvironmentValue`s!).

---

## 6. Real-World Shopify Flow Quirks & Gotchas (Already Solved for You)

1. **`discountApplications.value` is a GraphQL union:** Flow conditions cannot natively compare `PricingPercentageValue.percentage` inside a union. **Fix:** Filter on `order.currentTotalDiscountsSet.shopMoney.amount >= <amount>` in Flow, and send `subtotal`, `total`, `discounts`, and `discount_codes` in the webhook payload so the receiving bot can also compute exact `% off = discounts / (total + discounts)`.
2. **`inventory_quantity_changed` only gives store-wide `inventoryQuantityPrior`:** Shopify Flow does *not* expose a per-location prior delta natively. **Fix:** Scope to variants stocked at the 3PL location via `ArrayExpression(ANY)` on `productVariant.inventoryItem.inventoryLevels`, compare `productVariant.inventoryQuantity > / < inventoryQuantityPrior`, compute `delta`, and include **every location's current quantities (`location_levels`)** in the JSON payload.
3. **`Order updated` & `Product updated` require UI-selected monitored fields:** Importing `shopify::admin::order_updated` with empty `config_field_values: []` fails validation. **Fix:** Use zero-config portable triggers (`order_transaction_created` or `product_status_updated`) for plug-and-play import, and optionally swap to `Order updated` / `Product updated` inside the Flow editor if you want to pick 1–5 specific monitored fields.
4. **Missing street number without fragile regex:** Instead of regex, chain `AND` of `address1 not_empty_and_not_nil?` plus 10 `address1 not_include? "0".."9"` checks. 100% native, zero regex failures, instant validation.
5. **Shopify Flow exports DO NOT strip Authorization headers!** Always scrub `Bearer <token>` → `Bearer REPLACE_WITH_WEBHOOK_SECRET` (and recompute the SHA-256 prefix) before saving any `.flow` file to a shared folder, Desktop kit, or git repo.

---

## 7. Shopify Flow vs External / Bot Checks — Where Does Each Problem Belong?

| Put It in **Shopify Flow** (Free, Instant, Zero-Token) | Put It in an **External / Bot Routine** (Scheduled or API Check) |
|---|---|
| Anything Shopify natively knows the moment it happens: new paid orders, bad addresses, missing street/phone, PO Boxes, email typos, customer notes, fraud risk, wrong/split location, holds, 3PL request rejected, missing tracking, carrier events (`DELAYED`/`FAILURE`/`READY_FOR_PICKUP`), $0 price typos, oversell flags, drafted/archived products, stock hitting 0 / negative / low / back-in-stock, refunds, cancellations, chargebacks, native returns. | Anything that happens **silently outside Shopify** or **without an event**: 72-hour carrier black holes (no tracking scan posted at all), 3PL portal holds that don't write back to Shopify, prepaid 3PL shipping wallet balances running low, cross-system SOH drift (Shopify vs 3PL WMS vs ERP), or external returns-portal stuck RMAs (Redo/Loop/ReturnGO). |
