import os
import uuid
from automation.runner import run_automation
from domain.models import SelectionPolicy

def test_full_e2e_checkout_flow():
    """
    בדיקת אינטגרציה מקצה לקצה (E2E).
    מריצה את כל תהליך האוטומציה (חיפוש, הוספה לעגלה, רכישה)
    ומוודאת שצילום המסך של אישור ההזמנה נוצר בהצלחה.
    """
    # יצירת מזהה ייחודי לטסט
    request_id = f"test_e2e_{uuid.uuid4().hex[:8]}"
    search_query = "Pliers"
    
    # הפעלת מנוע האוטומציה שלנו במצב נסתר (Headless) כדי שהטסט ירוץ בצורה חלקה
    products = run_automation(
        request_id=request_id,
        search_query=search_query,
        policy=SelectionPolicy.CHEAPEST,
        headless=True
    )
    
    # וידוא 1: המנוע אכן מצא וחילץ מוצרים מה-DOM
    assert len(products) > 0, "No products were extracted during the E2E test."
    
    # וידוא 2: צילום המסך של ההוכחה אכן נוצר ונשמר פיזית בתיקייה
    expected_screenshot_path = os.path.join(
        os.getcwd(), 
        "proof_of_checkout", 
        f"proof_{request_id}.png"
    )
    
    assert os.path.exists(expected_screenshot_path), f"Screenshot not found at {expected_screenshot_path}"