# Chrome Computer-Use Extension — Quick How-To & Multi-Store Safety Guide

When Grok Bot installs or double-checks this Shopify Flow kit in Shopify Admin, it **must use the Chrome computer-use extension** attached to your real Chrome browser — **not** the bot's own Linux container browser.

---

## Why the Chrome Extension (and Not the Linux Browser)?

- Shopify Admin sits behind your real browser session, Shopify login, 2FA, passkeys, and multi-store switcher.
- A sandboxed Linux browser inside the bot's container does not have your authenticated Shopify session and usually hits login walls, captchas, or 2FA loops.
- Using the Chrome computer-use extension lets Grok Bot work directly inside your logged-in Shopify Flow tab, import the generated `.flow` files, and visually double-check every workflow as a single package.

---

## Quick Setup Checklist (Before Grok Bot Starts)

1. **Open your real Chrome browser** on the machine where the Chrome computer-use extension is installed and signed in.
2. **Verify the Chrome computer-use extension is enabled** in Chrome's toolbar (pin it so you can see when it's connected or asking for permission).
3. **Log into Shopify Admin** and open the exact store you want to install the kit on:
   ```text
   https://admin.shopify.com/store/<store_handle>/apps/flow
   ```
   *(If Shopify Flow isn't installed on that store yet, install the free [Shopify Flow app](https://apps.shopify.com/flow) first.)*
4. **Have the `ready-to-import/` folder accessible** on the same machine if uploading `.flow` files via the browser file picker.

---

## Pop-Ups & Prompts You May See (Completely Normal)

Setting up and running the Chrome computer-use extension often triggers a few one-time browser or OS pop-ups. Here's how to handle them smoothly:

| Pop-up / Prompt | Why It Appears | What to Do |
|---|---|---|
| **Chrome extension permission / "Allow access to this tab" banner** | Chrome asks you to confirm that the extension can view/control the active Shopify Admin tab. | Click **Allow** / **Connect** once on the Shopify Admin tab. |
| **"Debugging this browser" top info bar** | Chrome shows a small strip when an automation/computer-use extension attaches. | Normal — leave it open while Grok Bot installs and verifies the workflows. |
| **Shopify login / 2FA / passkey / "Select account" prompt** | Session expired or switching between Shopify stores triggered re-auth. | Let the store owner complete login/2FA directly; Grok Bot should pause and re-verify the store URL once logged back in. |
| **OS File Picker (macOS Finder / Windows Explorer)** | Clicking **Import → Add files** in Shopify Flow opens a native OS file dialog. | If the extension cannot interact with the native OS dialog directly, Grok Bot should pause and ask you to select the files from `ready-to-import/` (or drag-and-drop them into the Shopify Flow Import dropzone). |
| **Shopify Flow Import Preview / Confirmation modal** | Flow validates the `.flow` schema before enabling the **Import** button. | Grok Bot checks that the **Import** button is enabled (no red validation errors) and clicks **Import**. Every file lands safely as **Inactive (Draft)**. |

> **Tip for Grok Bot:** If any permission pop-up, 2FA prompt, or native OS file dialog blocks progress, **pause cleanly and tell the owner exactly which button/folder to click** instead of clicking randomly.

---

## CRITICAL: Multi-Store Safety Gate (4–5+ Stores)

If you manage multiple Shopify stores under the same Chrome profile / Shopify account, **it is very easy for a browser tab to still be sitting on the wrong store.**

Grok Bot **MUST pass this 3-point check before importing, editing, or verifying a single workflow**:

1. **Check the URL bar:**
   - Must match `https://admin.shopify.com/store/<expected_store_handle>/apps/flow` (exact `<store_handle>` from `store-config.json` / `ready-to-import/install-checklist.json`).
2. **Check the Shopify Admin store badge / store switcher:**
   - Visually confirm the store name in the top-right / sidebar switcher matches `store_name` in `store-config.json`.
3. **Cross-check with the owner if anything looks off:**
   - If Chrome is on a different store (e.g. Store A instead of Store B), **STOP immediately**.
   - Navigate directly to `https://admin.shopify.com/store/<expected_store_handle>/apps/flow` (or ask the owner to switch stores if prompted for auth), then re-run points 1 and 2 before touching **Import**.

**Re-run this check any time:**
- Chrome opens a new tab or redirects through `accounts.shopify.com`
- A login / store-picker pop-up appears
- You come back after pausing for a human click

---

## Smooth Import & Self-Check Pattern (For Grok Bot)

1. **Check existing workflows first:** Scan the Flow list for any `(TEST)` workflows already present so you don't create duplicates.
2. **Import calmly:**
   - Click **Import** (top right in Shopify Flow).
   - Add the `.flow` file(s) from `ready-to-import/`.
   - Confirm no schema error appears, then click **Import**.
   - Wait 2–4 seconds between imports if uploading individually or in small batches.
3. **Keep everything Inactive:** Do **not** click **Turn on workflow** during import.
4. **Double-check the package after import:**
   - Compare the Shopify Flow workflow list against `ready-to-import/install-checklist.json`.
   - Open at least 1–2 imported workflows to visually confirm:
     - Store-specific location/threshold values look right
     - The `Send HTTP request` URL is the new store's real webhook URL (not a placeholder or another store's URL)
     - No red warning triangles or validation errors appear
   - Report back to the owner with: target store confirmed, `X/X` workflows installed, `0` duplicates, and the recommended ON vs OFF list for their approval.
