# AI Bugs — Incorrect or Risky AI Recommendations

This document logs bugs that were caused by AI-generated code suggestions and how each was identified and fixed.

---

## Bug 1: Missing Address Fields (Timeout on Checkout Form)

**Problem:** The AI assumed that the demo user's billing address fields were auto-filled by the site and recommended simply clicking the "Continue" button.

**Root Cause:** The form failed validation because required fields (country, postcode, street number, state) were empty, causing a Timeout error when the bot tried to proceed.

**Fix:** Added explicit `fill()` and `select_option()` commands for all required address fields before clicking "Continue". Used `get_by_placeholder` and `data-test` selectors for stability.

---

## Bug 2: Broken Product Images (Relative URL Paths)

**Problem:** The AI extracted image URLs directly from `src` attributes without handling relative paths, causing broken images in the UI results screen.

**Root Cause:** The site returns image paths like `/assets/img/product.jpg` instead of full URLs. The AI code used these relative paths as-is.

**Fix:** Added a check: if the `src` does not start with `http`, the base URL is prepended to convert the relative path to an absolute URL.

---

## Bug 3: Timeout "Heisenbug" in Angular Forms

**Problem:** The E2E test passed successfully when logs were printed to the terminal, but crashed with a Timeout error when output was redirected to a text file (`>`).

**Root Cause:** Speed differences. Writing directly to a file is significantly faster than printing to the terminal. The bot typed the credentials and attempted to click "Login" too quickly, before Angular's animations had time to render the form steps and enable the buttons.

**Fix:** Replaced the instant `fill()` command with `press_sequentially(delay=100)`, which types character-by-character like a human and forces Angular to recognize each input change event.
