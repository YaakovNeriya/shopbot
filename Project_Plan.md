

Step 1: Workspace setup, architecture, and initial documentation
Folder structure
Create a clear directory tree with strict separation between layers:

ui/ – frontend (screens, static assets)

api/ – Flask routes / HTTP layer

services/ – business logic (search, purchase flows)

automation/ – Playwright scripts, selectors, retries

domain/ – domain models (Product, Cart, Order, SelectionPolicy)

Documentation files
Create the following files immediately:

AI_USAGE.md

README_AI_BUGS.md

Every AI usage, prompt, or bug caused by AI suggestions (for example unstable selectors or incorrect waits) will be documented during development, not at the end.

Step 2: Domain model
Product model
Implement a Product class with exactly these fields:

id

title

price

currency

product_url

source

Cart and Order models
Implement classes to manage:

Cart items, totals, and optional calculations

Order details and final checkout data

Selection policy enum
Define an Enum for product selection strategies, for example:

CHEAPEST

FIRST

This Enum lives in the Domain layer so product selection logic can be unit-tested and is not hardcoded inside the Playwright automation.

Step 3: Automation layer (Playwright) against practicesoftwaretesting.com
Request ID propagation
The main automation function receives a request_id (UUID). All log messages include this request_id, so logs can be grouped by run.

Robustness

Use explicit waits and predefined timeouts only.

Avoid fixed sleep calls.

Add retry/backoff wrappers around fragile actions (for example: clicking the “Add to cart” button or waiting for checkout elements to appear).

End-to-end flow
Implement the following steps using Playwright:

Open browser (support both headless and headed modes for debugging).

Navigate to the target site (practicesoftwaretesting.com).

Perform search and filtering based on the UI query.

Collect results from the DOM only (no direct API calls).

Normalize results into Product objects.

Select a product based on the SelectionPolicy Enum.

Add the product to the cart.

Proceed to Checkout.

Fill fake shipping details.

Capture a Screenshot of the final confirmation page as proof.

Step 4: Backend (Flask) – asynchronicity and status reporting
Start route: POST /api/search

Accepts search parameters from the UI.

Generates a request_id (UUID).

Starts the automation in a background thread (for example threading.Thread).

Returns the request_id immediately to the client so the HTTP request is not blocked.

Status route: GET /api/status/<request_id>

Implements Server-Sent Events (SSE).

Streams log entries and step updates to the UI in real time:

Step name

Timestamps / durations

Errors, if any

This avoids aggressive polling and gives a live trace view.

Step 5: Frontend (UI)
Build a shell web application with 4 clear screens that talk only to your backend (no direct calls to the shop’s API):

Search screen

Fields for query and filters (e.g., max price).

On submit: call POST /api/search and store the returned request_id.

Status / Trace screen

Connects to GET /api/status/<request_id> via SSE.

Displays live log messages and step statuses (e.g., “Searching…”, “Adding to cart…”, “Checkout completed”).

Results screen

Displays products collected by the automation (name, price, image, link).

Shows a “Buy” / “Select” button that triggers the purchase flow (if separate).

Result / Checkout screen

Shows the final checkout data and/or confirmation.

Optionally renders the path to the Screenshot or a simple success message.

Step 6: Automated testing
Unit tests

Test price and currency normalization.

Test cart calculations (if implemented).

Test SelectionPolicy behavior (CHEAPEST, FIRST, etc.).

Integration / E2E test

Runs the full flow:

Start search

Select product

Add to cart

Checkout success

Verifies that a confirmation Screenshot is generated.

Step 7: Packaging and submission (GitHub)
Ensure README.md includes:

Setup and run instructions

Required environment variables (e.g., demo credentials)

High-level description of the automation flow

Ensure AI_USAGE.md is complete:

Tools used (Gemini, Claude, Perplexity, GPT)

3–5 real prompts

How secret leakage was prevented (no real credentials in prompts, etc.)

Ensure README_AI_BUGS.md is up to date:

Examples of wrong or risky AI suggestions (e.g., unstable selectors, incorrect waits)

How each issue was identified and fixed

Save automated test output to a separate file (e.g., test_results.txt).

Include the final Checkout confirmation Screenshot in the repository.