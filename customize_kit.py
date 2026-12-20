#!/usr/bin/env python3
"""
customize_kit.py — Zero-dependency Shopify Flow starter kit customizer.

Reads sanitized .flow templates from flows/ (or current folder), applies your
store-config.json (locations, country, timezone, thresholds, webhook URLs &
Bearer tokens), recomputes valid <sha256>:<json> checksums, and writes
ready-to-import .flow files.

Usage:
  python3 customize_kit.py --config store-config.json --out ready-to-import
  python3 customize_kit.py --config store-config.json --out ready-to-import --only-top-10
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys

TOP_10_FILES = {
    "test-order-bad-shipping-address.flow",
    "test-order-missing-street-number.flow",
    "test-order-missing-phone-number.flow",
    "test-order-has-customer-note.flow",
    "test-order-high-fraud-risk.flow",
    "test-order-wrong-fulfillment-location.flow",
    "test-order-unfulfilled-past-48h.flow",
    "test-product-price-set-to-zero.flow",
    "test-stock-oversold-negative.flow",
    "test-dispute-chargeback-opened.flow",
}

CHANNEL_TO_BUCKET = {
    "orders_returns_disputes": "orders",
    "orders_and_disputes": "orders",
    "products_and_stock": "inventory_and_products",
    "delivery_and_3pl": "fulfillment_and_delivery",
    "delivery": "fulfillment_and_delivery",
    "holds": "holds",
}

PLACEHOLDER_STORE_NAMES = {"", "My Shopify Store"}
PLACEHOLDER_HANDLES = {"", "my-store-handle"}
PLACEHOLDER_FLOW_URLS = {"", "https://admin.shopify.com/store/my-store-handle/apps/flow"}


def resolve_store_context(cfg):
    store_name = str(cfg.get("store_name") or "").strip()
    store_handle = str(cfg.get("store_handle") or "").strip()
    flow_app_url = str(cfg.get("shopify_flow_app_url") or "").strip()

    if store_name in PLACEHOLDER_STORE_NAMES:
        store_name = ""
    if store_handle in PLACEHOLDER_HANDLES:
        store_handle = ""
    if flow_app_url in PLACEHOLDER_FLOW_URLS:
        flow_app_url = ""

    if not store_handle and flow_app_url:
        m = re.search(r"admin\.shopify\.com/store/([^/?#]+)", flow_app_url)
        if m and m.group(1) not in PLACEHOLDER_HANDLES:
            store_handle = m.group(1)

    if store_handle and not flow_app_url:
        flow_app_url = f"https://admin.shopify.com/store/{store_handle}/apps/flow"

    admin_url = f"https://admin.shopify.com/store/{store_handle}" if store_handle else ""

    ctx = {}
    if store_name:
        ctx["store"] = store_name
    if store_handle:
        ctx["store_handle"] = store_handle
    if admin_url:
        ctx["shopify_admin_url"] = admin_url
    if flow_app_url:
        ctx["shopify_flow_app_url"] = flow_app_url
    return ctx


def inject_store_context(body_str, store_ctx):
    if not store_ctx:
        return body_str
    stripped = body_str.rstrip()
    if not (stripped.lstrip().startswith("{") and stripped.endswith("}")):
        return body_str
    additions = []
    for key, val in store_ctx.items():
        if f'"{key}"' not in stripped:
            additions.append(f"{json.dumps(key)}: {json.dumps(val)}")
    if not additions:
        return body_str
    inner = stripped[:-1].rstrip()
    sep = "" if inner.endswith("{") else ", "
    return f"{inner}{sep}{', '.join(additions)}}}"


def walk_condition_literals(node, fn):
    if not isinstance(node, dict):
        return
    if node.get("operation_type") == "Comparison":
        lhs = node.get("lhs", {})
        rhs = node.get("rhs", {})
        if isinstance(lhs, dict) and isinstance(rhs, dict) and rhs.get("comparison_value_type") == "LiteralValue":
            fn(lhs, rhs, node)
    for k in ("lhs", "rhs", "operation"):
        if isinstance(node.get(k), dict):
            walk_condition_literals(node[k], fn)


def build_remote_territory_condition(codes):
    codes = [str(c).strip() for c in codes if str(c).strip()]
    if not codes:
        codes = ["HI", "AK", "PR"]
    seq = [0]

    def uid(pfx):
        seq[0] += 1
        return f"{pfx}{seq[0]:021d}"[:26]

    def cmp_node(parent_uuid, code):
        u = uid("01CMP")
        return {
            "uuid": u,
            "parent_uuid": parent_uuid,
            "lhs": {
                "uuid": uid("01LHS"),
                "parent_uuid": u,
                "value": "order.shippingAddress.provinceCode",
                "comparison_value_type": "EnvironmentValue",
                "full_environment_path": "order.shippingAddress.provinceCode",
            },
            "rhs": {
                "uuid": uid("01RHS"),
                "parent_uuid": u,
                "value": code,
                "comparison_value_type": "LiteralValue",
            },
            "value_type": "EnvironmentScalarDefinition:String",
            "operator": "==",
            "operation_type": "Comparison",
        }

    def build(idx, parent_uuid=None):
        u = uid("01LOG")
        node = {"uuid": u, "operator": "OR", "operation_type": "LogicalExpression"}
        if parent_uuid:
            node["parent_uuid"] = parent_uuid
        if len(codes) == 1:
            node["lhs"] = cmp_node(u, codes[0])
            return node
        node["lhs"] = cmp_node(u, codes[idx])
        if idx == len(codes) - 2:
            node["rhs"] = cmp_node(u, codes[idx + 1])
        else:
            node["rhs"] = build(idx + 1, u)
        return node

    return build(0)


def customize_doc(filename, doc, cfg, webhook_channel):
    root = doc["root"]

    prefix = cfg.get("workflow_prefix", "(TEST) ")
    wf_name = root.get("workflow_name", "")
    if wf_name.startswith("(TEST) ") and prefix != "(TEST) ":
        root["workflow_name"] = prefix + wf_name[len("(TEST) "):]

    primary_3pl = cfg.get("primary_3pl_location", "Future Warehouse China")
    allowed_dig = cfg.get("allowed_digital_locations") or []
    secondary_loc = allowed_dig[0] if allowed_dig else primary_3pl
    excl_tags = cfg.get("excluded_exchange_tags") or []
    excl_tag = excl_tags[0] if excl_tags else "x-redo"
    country = cfg.get("domestic_country_code", "AU")
    tz = cfg.get("timezone", "Australia/Melbourne")
    thresholds = cfg.get("thresholds", {})
    hv = str(thresholds.get("high_value_order", 500))
    lref = str(thresholds.get("large_refund", 200))
    hdisc = str(thresholds.get("heavy_discount_amount", 100))
    lstock = str(thresholds.get("low_stock_max", 5))
    sla_h = str(thresholds.get("unfulfilled_sla_hours", 48))

    bucket_name = CHANNEL_TO_BUCKET.get(webhook_channel, "orders")
    webhooks = cfg.get("webhooks", {})
    wh = webhooks.get(bucket_name) or webhooks.get("orders") or {}
    wh_url = wh.get("url")
    wh_tok = wh.get("bearer_token", "REPLACE_WITH_WEBHOOK_SECRET")
    store_ctx = resolve_store_context(cfg)

    for step in root.get("steps", []):
        tid = step.get("task_id", "")
        fields = step.get("config_field_values", [])

        if tid == "shopify::flow::scheduled_time":
            for f in fields:
                if f.get("config_field_id") == "recurrence":
                    f["value"] = re.sub(r"TZID=[^:]+:", f"TZID={tz}:", f["value"])

        if tid == "shopify::flow::fetch::orders" and filename == "test-order-unfulfilled-past-48h.flow":
            for f in fields:
                if f.get("config_field_id") == "query":
                    f["value"] = f["value"].replace("48 hours", f"{sla_h} hours")

        if tid == "shopify::flow::condition":
            for f in fields:
                if f.get("config_field_id") != "condition":
                    continue
                if filename == "test-order-remote-territory-hi-ak-pr.flow" and "remote_territory_codes" in cfg:
                    cond = build_remote_territory_condition(cfg["remote_territory_codes"])
                    f["value"] = json.dumps(cond, separators=(",", ":"))
                    continue
                cond = json.loads(f["value"])

                def update_lit(lhs, rhs, cmp_n):
                    fp = lhs.get("full_environment_path", "")
                    val = rhs.get("value", "")
                    if val == "Future Warehouse China":
                        rhs["value"] = primary_3pl
                    elif val == "Digital Redo":
                        rhs["value"] = secondary_loc
                    elif val == "x-redo" and fp == "order.tags" and excl_tags:
                        rhs["value"] = excl_tag
                    elif fp == "order.shippingAddress.countryCodeV2" and val == "AU":
                        rhs["value"] = country
                    elif filename == "test-order-high-value-500-plus.flow" and fp == "order.currentTotalPriceSet.shopMoney.amount":
                        rhs["value"] = hv
                    elif filename == "test-order-large-refund-or-cancel.flow" and fp == "refund.totalRefundedSet.shopMoney.amount":
                        rhs["value"] = lref
                    elif filename == "test-order-heavy-discount-40-pct-plus.flow" and fp == "order.currentTotalDiscountsSet.shopMoney.amount":
                        rhs["value"] = hdisc
                    elif filename == "test-stock-low-stock-5-or-less.flow" and fp == "productVariant.inventoryQuantity" and cmp_n.get("operator") == "<=":
                        rhs["value"] = lstock

                walk_condition_literals(cond, update_lit)
                f["value"] = json.dumps(cond, separators=(",", ":"))

        if tid == "shopify::flow::send_http":
            for f in fields:
                cid = f.get("config_field_id")
                if cid == "url" and wh_url:
                    f["value"] = wh_url
                elif cid == "headers":
                    f["value"] = f["value"].replace("REPLACE_WITH_WEBHOOK_SECRET", wh_tok)
                elif cid == "body":
                    if "Future Warehouse China" in f["value"]:
                        f["value"] = f["value"].replace("Future Warehouse China", primary_3pl)
                    f["value"] = inject_store_context(f["value"], store_ctx)

    if filename == "test-order-high-value-500-plus.flow" and hv != "500":
        root["workflow_name"] = root["workflow_name"].replace("$500+", f"${hv}+")
    elif filename == "test-stock-low-stock-5-or-less.flow" and lstock != "5":
        root["workflow_name"] = root["workflow_name"].replace("(5 or Less)", f"({lstock} or Less)")
    elif filename == "test-order-unfulfilled-past-48h.flow" and sla_h != "48":
        root["workflow_name"] = root["workflow_name"].replace("48h", f"{sla_h}h")
    elif filename == "test-order-international-non-au.flow" and country != "AU":
        root["workflow_name"] = root["workflow_name"].replace("Non-AU", f"Non-{country}")

    return doc


def main():
    ap = argparse.ArgumentParser(description="Customize Shopify Flow .flow starter kit for any store.")
    ap.add_argument("--config", required=True, help="Path to store-config.json")
    ap.add_argument("--out", default="ready-to-import", help="Output directory for customized .flow files")
    ap.add_argument("--only-top-10", action="store_true", help="Generate only the Top 10 starter workflows")
    args = ap.parse_args()

    kit_root = pathlib.Path(__file__).resolve().parent
    flows_dir = kit_root / "flows" if (kit_root / "flows").is_dir() else kit_root
    manifest_path = kit_root / "manifest.json"
    cfg_path = pathlib.Path(args.config)
    out_dir = pathlib.Path(args.out)

    if not cfg_path.exists():
        print(f"ERROR: Config file not found: {cfg_path}", file=sys.stderr)
        sys.exit(1)

    cfg = json.loads(cfg_path.read_text("utf-8"))
    channel_map = {}
    if manifest_path.exists():
        m = json.loads(manifest_path.read_text("utf-8"))
        for w in m.get("workflows", []):
            channel_map[w["filename"]] = w.get("webhook_channel", "orders")

    out_dir.mkdir(parents=True, exist_ok=True)
    src_files = sorted(flows_dir.glob("*.flow"))
    if args.only_top_10:
        src_files = [p for p in src_files if p.name in TOP_10_FILES]

    if not src_files:
        print(f"ERROR: No .flow files found in {flows_dir}", file=sys.stderr)
        sys.exit(1)

    ok = 0
    for src in src_files:
        raw = src.read_text("utf-8")
        _, body = raw.split(":", 1)
        doc = json.loads(body)
        doc = customize_doc(src.name, doc, cfg, channel_map.get(src.name, "orders"))
        out_json = json.dumps(doc, separators=(",", ":"))
        out_sig = hashlib.sha256(out_json.encode("utf-8")).hexdigest()
        dst = out_dir / src.name
        dst.write_text(f"{out_sig}:{out_json}", encoding="utf-8")

        v_sig, v_body = dst.read_text("utf-8").split(":", 1)
        assert v_sig == hashlib.sha256(v_body.encode("utf-8")).hexdigest(), f"Checksum mismatch: {src.name}"
        ok += 1

    mode = "Top 10 starter" if args.only_top_10 else "Full"
    print(f"DONE ({mode} mode): generated & SHA-256 verified {ok} .flow files in {out_dir}")


if __name__ == "__main__":
    main()
