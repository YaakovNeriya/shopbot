import logging
import uuid
import os
import time
from typing import List, Callable, TypeVar
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from dotenv import load_dotenv
from domain.models import Product, SelectionPolicy

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

T = TypeVar('T')


def retry_action(action: Callable[[], T], request_id: str, description: str = "action",
                 max_retries: int = 3, backoff_factor: int = 2) -> T:
    """
    Retries a callable action with exponential backoff on failure.
    Logs each retry attempt with the request_id for traceability.
    """
    last_exception = None
    for attempt in range(max_retries):
        try:
            return action()
        except (PlaywrightTimeoutError, Exception) as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = backoff_factor ** attempt
                logging.warning(
                    f"[RequestId: {request_id}] Retry {attempt + 1}/{max_retries} "
                    f"for '{description}' failed: {str(e)}. Retrying in {wait_time}s..."
                )
                time.sleep(wait_time)
            else:
                logging.error(
                    f"[RequestId: {request_id}] All {max_retries} attempts "
                    f"for '{description}' failed: {str(e)}"
                )
    raise last_exception


def run_automation(request_id: str, search_query: str,
                   policy: SelectionPolicy = SelectionPolicy.FIRST,
                   headless: bool = True,
                   max_price: float = None) -> List[Product]:
    total_start = time.time()
    logging.info(f"[RequestId: {request_id}] Step 1: Starting automation run...")
    products: List[Product] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()

        try:
            # --- Step 2: Navigate ---
            step_start = time.time()
            target_url = "https://practicesoftwaretesting.com/"
            logging.info(f"[RequestId: {request_id}] Step 2: Navigating to {target_url}")
            page.goto(target_url, wait_until="networkidle", timeout=30000)
            page.wait_for_selector("app-root", timeout=10000)
            logging.info(f"[RequestId: {request_id}] Step 2 completed in {time.time() - step_start:.2f}s")

            # --- Step 3: Search ---
            step_start = time.time()
            logging.info(f"[RequestId: {request_id}] Step 3: Searching for query: '{search_query}'")
            search_input = page.locator("[data-test='search-query']")
            search_input.wait_for(state="visible", timeout=5000)
            search_input.fill(search_query)
            # Wait for the actual search API response before extracting results
            with page.expect_response(
                lambda resp: "/products" in resp.url and resp.status == 200,
                timeout=15000
            ):
                page.locator("[data-test='search-submit']").click()

            logging.info(f"[RequestId: {request_id}] Waiting for search results to render...")
            page.wait_for_load_state("networkidle")
            page.wait_for_selector(".card", timeout=15000)
            logging.info(f"[RequestId: {request_id}] Step 3 completed in {time.time() - step_start:.2f}s")

            # --- Step 4: Extract and normalize products ---
            step_start = time.time()
            logging.info(f"[RequestId: {request_id}] Step 4: Extracting and normalizing products...")
            product_elements = page.locator(".card").all()

            for index, card in enumerate(product_elements):
                try:
                    title = card.locator(".card-title").inner_text().strip()

                    # חילוץ מחיר ונורמליזציה
                    raw_price = card.locator("[data-test^='product-price']").inner_text().strip()
                    currency = raw_price[0] if not raw_price[0].isdigit() else "$"
                    price_value = float(raw_price.replace(currency, "").strip())

                    # חילוץ הקישור לעמוד המוצר
                    product_url_attr = card.get_attribute("href")
                    product_url = f"{target_url.rstrip('/')}/{product_url_attr.lstrip('/')}" if product_url_attr else ""

                    # חילוץ הקישור לתמונה ותיקון הנתיב היחסי לנתיב מלא (Bug #2 fix)
                    raw_image_url = card.locator(".card-img-top").get_attribute("src")
                    if raw_image_url and not raw_image_url.startswith("http"):
                        image_url = f"{target_url.rstrip('/')}/{raw_image_url.lstrip('/')}"
                    else:
                        image_url = raw_image_url

                    product = Product(
                        id=f"prod_{index}",
                        title=title,
                        price=price_value,
                        currency=currency,
                        product_url=product_url,
                        source="practicesoftwaretesting",
                        image_url=image_url
                    )
                    products.append(product)
                except Exception as parse_err:
                    logging.warning(f"[RequestId: {request_id}] Failed to parse a product card: {str(parse_err)}")

            # סינון לפי מחיר מקסימלי (אם הוגדר)
            if max_price is not None:
                before_count = len(products)
                products = [p for p in products if p.price <= max_price]
                logging.info(
                    f"[RequestId: {request_id}] Price filter applied (max ${max_price}): "
                    f"{before_count} -> {len(products)} products"
                )

            if not products:
                logging.warning(f"[RequestId: {request_id}] No products found. Stopping automation.")
                return products

            logging.info(
                f"[RequestId: {request_id}] Step 4 completed in {time.time() - step_start:.2f}s "
                f"- {len(products)} products found"
            )

            # --- Step 5: Select product and add to cart ---
            step_start = time.time()
            logging.info(f"[RequestId: {request_id}] Step 5: Selecting product based on policy: {policy.name}")
            if policy == SelectionPolicy.CHEAPEST:
                selected_product = min(products, key=lambda p: p.price)
            else:
                selected_product = products[0]

            logging.info(
                f"[RequestId: {request_id}] Selected: '{selected_product.title}' "
                f"- {selected_product.currency}{selected_product.price}"
            )

            page.goto(selected_product.product_url, wait_until="networkidle", timeout=30000)

            # Add to cart with retry
            def add_to_cart():
                add_btn = page.locator("[data-test='add-to-cart']")
                add_btn.wait_for(state="visible", timeout=5000)
                add_btn.click()
                page.locator(".toast-message, .toast-body").first.wait_for(state="visible", timeout=10000)

            retry_action(add_to_cart, request_id, description="Add to cart")
            logging.info(
                f"[RequestId: {request_id}] Step 5 completed in {time.time() - step_start:.2f}s "
                f"- Product added to cart"
            )

            # --- Step 6: Checkout ---
            step_start = time.time()
            logging.info(f"[RequestId: {request_id}] Step 6: Proceeding to checkout...")

            # Navigate to cart
            page.locator("[data-test='nav-cart']").click()
            page.wait_for_selector("[data-test='proceed-1']", state="visible", timeout=15000)

            # Proceed to login — with retry
            def click_proceed_1():
                page.locator("[data-test='proceed-1']").wait_for(state="visible", timeout=10000)
                page.locator("[data-test='proceed-1']").click()
                page.wait_for_selector("[data-test='email']", state="visible", timeout=10000)

            retry_action(click_proceed_1, request_id, description="Proceed to login")

            # Login — human-like typing (Bug #3 fix — Heisenbug)
            logging.info(f"[RequestId: {request_id}] Logging in with demo credentials...")

            demo_email = os.getenv("DEMO_EMAIL")
            demo_password = os.getenv("DEMO_PASSWORD")
            if not demo_email or not demo_password:
                raise ValueError("Configuration error: Missing DEMO_EMAIL or DEMO_PASSWORD in .env file.")

            page.locator("[data-test='email']").press_sequentially(demo_email, delay=100)
            page.locator("[data-test='password']").press_sequentially(demo_password, delay=100)
            page.locator("[data-test='login-submit']").click()

            # Wait for login to complete — explicit wait
            page.wait_for_selector("[data-test='proceed-2']", state="visible", timeout=20000)
            page.locator("[data-test='proceed-2']").click()

            # Billing address — wait for form fields to fully load
            page.wait_for_selector("[data-test='country']", state="visible", timeout=15000)
            # Wait for Angular to finish loading user data into the address form
            page.wait_for_load_state("networkidle")
            logging.info(f"[RequestId: {request_id}] Filling billing address details...")

            page.locator("[data-test='country']").select_option(index=1)

            postcode = page.locator(
                "input[placeholder*='Postcode'], input[formcontrolname='postcode'], [data-test='postcode']"
            ).first
            postcode.wait_for(state="visible", timeout=5000)
            postcode.fill("12345")

            street = page.locator(
                "input[placeholder*='42'], input[formcontrolname='street_number'], [data-test='house_number']"
            ).first
            street.wait_for(state="visible", timeout=5000)
            street.fill("42")

            state_field = page.locator(
                "input[placeholder*='State'], input[formcontrolname='state'], [data-test='state']"
            ).first
            state_field.wait_for(state="visible", timeout=5000)
            state_field.fill("Tel Aviv")

            page.wait_for_load_state("networkidle")

            # Proceed to payment — with retry
            def click_proceed_3():
                btn = page.locator("[data-test='proceed-3']")
                btn.wait_for(state="visible", timeout=10000)
                # Ensure button is enabled (Angular may disable it during validation)
                page.wait_for_function(
                    "() => !document.querySelector('[data-test=\"proceed-3\"]').disabled",
                    timeout=10000
                )
                btn.click()
                page.wait_for_selector("[data-test='payment-method']", state="visible", timeout=15000)

            retry_action(click_proceed_3, request_id, description="Proceed to payment")

            # Payment
            logging.info(f"[RequestId: {request_id}] Filling payment details...")
            page.locator("[data-test='payment-method']").select_option("cash-on-delivery")

            # Complete order — with retry
            def click_finish():
                page.locator("[data-test='finish']").wait_for(state="visible", timeout=10000)
                page.locator("[data-test='finish']").click()
                page.wait_for_selector(".help-block:has-text('Payment was successful')", timeout=20000)

            retry_action(click_finish, request_id, description="Complete checkout")

            logging.info(f"[RequestId: {request_id}] Step 6 completed in {time.time() - step_start:.2f}s - Order confirmed!")

            # --- Step 7: Screenshot ---
            step_start = time.time()
            logging.info(f"[RequestId: {request_id}] Step 7: Capturing proof screenshot...")
            checkout_dir = os.path.join(os.getcwd(), "proof_of_checkout")
            os.makedirs(checkout_dir, exist_ok=True)
            screenshot_path = os.path.join(checkout_dir, f"proof_{request_id}.png")
            page.wait_for_load_state("networkidle")
            page.screenshot(path=screenshot_path, full_page=True)
            logging.info(
                f"[RequestId: {request_id}] Step 7 completed in {time.time() - step_start:.2f}s "
                f"- Screenshot saved at {screenshot_path}"
            )

        except PlaywrightTimeoutError:
            logging.error(
                f"[RequestId: {request_id}] Error: The page took too long to respond. "
                f"A step timed out during execution."
            )
        except ValueError as ve:
            logging.error(f"[RequestId: {request_id}] Configuration error: {str(ve)}")
        except Exception as e:
            logging.error(f"[RequestId: {request_id}] General automation error: {str(e)}")
        finally:
            logging.info(f"[RequestId: {request_id}] Closing browser. Total run time: {time.time() - total_start:.2f}s")
            browser.close()

    return products


if __name__ == "__main__":
    test_request_id = str(uuid.uuid4())
    extracted = run_automation(
        request_id=test_request_id,
        search_query="Pliers",
        policy=SelectionPolicy.CHEAPEST,
        headless=False
    )