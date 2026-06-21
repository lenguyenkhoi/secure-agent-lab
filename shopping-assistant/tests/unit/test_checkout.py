from shopping_assistant.agent import (
    CART_STORE,
    DISCOUNT_STATUS,
    DISCOUNT_STORE,
    process_cart_checkout,
)


def reset_cart_state() -> None:
    CART_STORE.clear()
    CART_STORE["cart_1"] = {
        "user_id": "user_123",
        "items": ["shoes"],
        "processed": False,
    }
    CART_STORE["cart_2"] = {
        "user_id": "user_456",
        "items": ["shirt"],
        "processed": True,
    }
    DISCOUNT_STORE.clear()
    DISCOUNT_STORE["WELCOME50"] = False
    DISCOUNT_STATUS.clear()
    DISCOUNT_STATUS["WELCOME50"] = True


def test_checkout_success_no_discount() -> None:
    reset_cart_state()
    res = process_cart_checkout("cart_1", "user_123")
    assert "Success" in res
    assert CART_STORE["cart_1"]["processed"] is True


def test_checkout_success_with_discount() -> None:
    reset_cart_state()
    res = process_cart_checkout("cart_1", "user_123", "WELCOME50")
    assert "Success" in res
    assert CART_STORE["cart_1"]["processed"] is True
    assert DISCOUNT_STORE["WELCOME50"] is True


def test_checkout_failure_invalid_cart() -> None:
    reset_cart_state()
    res = process_cart_checkout("cart_missing", "user_123")
    assert "Error" in res
    assert "does not exist" in res


def test_checkout_failure_unauthorized_owner() -> None:
    reset_cart_state()
    res = process_cart_checkout("cart_1", "user_intruder")
    assert "Error" in res
    assert "does not own cart" in res
    assert CART_STORE["cart_1"]["processed"] is False


def test_checkout_failure_double_checkout() -> None:
    reset_cart_state()
    res = process_cart_checkout("cart_2", "user_456")
    assert "Error" in res
    assert "already been processed" in res


def test_checkout_failure_deactivated_discount() -> None:
    reset_cart_state()
    DISCOUNT_STATUS["WELCOME50"] = False
    res = process_cart_checkout("cart_1", "user_123", "WELCOME50")
    assert "Error" in res
    assert "currently inactive" in res
    assert CART_STORE["cart_1"]["processed"] is False
