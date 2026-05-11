# ShopBot — E2E E-Commerce Automation

## Project Description

ShopBot is an end-to-end (E2E) automation system built with Python. The system automatically searches for products, selects the cheapest one, adds it to the shopping cart, and completes a full checkout process on an e-commerce demo site.

The project wraps the Playwright automation engine in a Flask server and provides a web UI for triggering the automation and viewing real-time logs via Server-Sent Events (SSE).

## Target Site

[Practice Software Testing](https://practicesoftwaretesting.com/) — a public demo e-commerce site designed for testing.

## Architecture

The project follows a layered architecture with clear separation of concerns:

| Layer | Directory | Responsibility |
|-------|-----------|----------------|
| **Domain** | `domain/` | Data models (`Product`, `Cart`, `Order`, `SelectionPolicy`) as Python dataclasses |
| **Automation** | `automation/` | Playwright engine — search, DOM extraction, cart, login, checkout, retry/backoff |
| **Services** | `services/` | Background thread execution, SSE log queues, result storage |
| **API** | `api/` | Flask endpoints with input validation |
| **UI** | `templates/` | Single-page HTML/JS frontend with 4 screens |
| **Tests** | `tests/` | Unit tests (models) + E2E integration test |

## Automation Flow

```
1. User enters search query + optional max price filter in the UI
2. POST /api/search → generates request_id, starts automation in background thread
3. Playwright opens browser → navigates to target site
4. Searches for query → extracts products from DOM → normalizes data
5. Filters by max price (if set) → selects cheapest product
6. Adds to cart → proceeds to checkout
7. Logs in with demo credentials → fills billing address
8. Completes payment (cash on delivery) → captures confirmation screenshot
9. UI receives real-time step updates via SSE throughout the process
```

## Prerequisites

- Python 3.9+
- pip package manager

## Setup & Installation

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate    # Linux/Mac
   # venv\Scripts\activate     # Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install flask playwright python-dotenv pytest
   playwright install chromium
   ```

3. **Create a `.env` file in the project root:**
   ```
   DEMO_EMAIL=customer@practicesoftwaretesting.com
   DEMO_PASSWORD=welcome01
   ```
   > These are the demo site's public test credentials.

## Running the Application

**Start the Flask server:**
```bash
python -m api.app
```

Then open [http://localhost:5000](http://localhost:5000) in your browser.

## Running Tests

**Run all tests (unit + E2E):**
```bash
python -m pytest tests/ -v
```

**Run E2E test only (with live logs):**
```bash
python -m pytest tests/test_e2e.py -s --log-cli-level=INFO
```

**Save test output to file:**
```bash
python -m pytest tests/ -v > test_output.txt
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DEMO_EMAIL` | Login email for the demo e-commerce site |
| `DEMO_PASSWORD` | Login password for the demo e-commerce site |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the frontend UI |
| `POST` | `/api/search` | Starts automation (accepts `query`, `headless`, `max_price`) |
| `GET` | `/api/status/<request_id>` | SSE stream of real-time logs |
| `GET` | `/api/results/<request_id>` | Returns scraped product data |
