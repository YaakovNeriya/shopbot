# AI Tools Used In This Project

During the development of this project I used several AI assistants, each for a different purpose:

- **Gemini** – Used as my main "flow partner" while building the project. I used it to draft code, structure the automation flow, and iterate quickly on implementation ideas.

- **Claude** – Used mainly for **review and improvement** of what Gemini produced. I asked Claude to suggest architectural refinements, edge cases to consider, and ways to make the code cleaner and more robust.

- **Perplexity** and **GPT** – Used primarily for **learning and understanding**. I used them to study concepts I was less confident about (e.g., specific Playwright patterns, Python threading, SSE, and clean architecture ideas) and then applied that understanding in the code.

---

## Prompts Used During Development

### Prompt 1 — Structuring the Automation Flow
> "I need to build a Playwright automation script in Python that: opens a browser, navigates to an e-commerce site, searches for a product, extracts all results from the DOM (name, price, image, URL), selects the cheapest one, adds it to the cart, and completes checkout. Structure the code with clear steps and logging."

### Prompt 2 — Real-Time Log Streaming with SSE
> "How do I implement Server-Sent Events (SSE) with Flask so that my frontend receives real-time log updates from a background thread running Playwright automation? I need the UI to show a live trace of the automation steps."

### Prompt 3 — Fixing Angular Form Timeout Issues
> "My Playwright E2E test passes when logs are printed to the screen but fails with a Timeout error when output is redirected to a file. The target site uses Angular. Why would this happen and how do I fix it?"

### Prompt 4 — Retry Mechanism for Fragile Actions
> "Write a Python retry wrapper function with exponential backoff that I can use to wrap Playwright click actions that sometimes fail due to page loading delays. It should log each retry attempt with a request ID."

### Prompt 5 — Clean Architecture for Web Automation
> "How should I structure a Python project that combines Flask (API), Playwright (automation), and a simple HTML frontend? I want clear separation between domain models, automation logic, business services, and the API layer."

---

## Risky or Incorrect AI Recommendations

See [README_AI_BUGS.md](README_AI_BUGS.md) for detailed examples of AI bugs encountered during development, including:
- Wrong assumptions about auto-filled form fields (Bug #1)
- Broken image URLs from relative paths (Bug #2)
- Timeout "Heisenbug" caused by typing speed in Angular forms (Bug #3)

---

## Preventing Secret Leakage

- All credentials (demo email and password) are stored in a `.env` file that is listed in `.gitignore`.
- No real passwords, tokens, or API keys were ever included in AI prompts.
- The `.env` file uses the site's **public demo credentials** (`customer@practicesoftwaretesting.com`), which are openly available on the demo site's login page.
- Environment variables are loaded at runtime using `python-dotenv` and accessed via `os.getenv()`.