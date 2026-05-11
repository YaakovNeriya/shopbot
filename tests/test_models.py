import pytest
from domain.models import Product, Cart, SelectionPolicy

def test_product_normalization():
    """
    בודק שיצירת אובייקט מוצר שומרת את הטיפוסים המנורמלים כראוי
    (לדוגמה שמחיר הוא מסוג float).
    """
    product = Product(
        id="prod_1",
        title="Test Pliers",
        price=14.50,
        currency="$",
        product_url="https://example.com/prod1",
        source="test_site"
    )
    
    assert product.price == 14.50
    assert isinstance(product.price, float)
    assert product.currency == "$"

def test_cart_total_price():
    """
    בודק שהחישוב של סך העגלה מחבר נכון את מחירי כל המוצרים שבה.
    """
    cart = Cart()
    p1 = Product(id="1", title="Item A", price=10.0, currency="$", product_url="", source="")
    p2 = Product(id="2", title="Item B", price=25.5, currency="$", product_url="", source="")
    
    cart.items.append(p1)
    cart.items.append(p2)
    
    # הבדיקה האמיתית - מוודאים שסכום העגלה הוא בדיוק 35.5
    assert cart.total_price == 35.5

def test_selection_policy():
    """
    בודק שמאפייני מדיניות הבחירה קיימים ומוגדרים נכון.
    """
    assert SelectionPolicy.CHEAPEST.name == "CHEAPEST"
    assert SelectionPolicy.FIRST.name == "FIRST"