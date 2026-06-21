from shopping_assistant.agent import (
    DISCOUNT_STATUS,
    DISCOUNT_STORE,
    update_discount_status,
)


def reset_discount_state() -> None:
    DISCOUNT_STORE.clear()
    DISCOUNT_STORE["WELCOME50"] = False
    DISCOUNT_STATUS.clear()
    DISCOUNT_STATUS["WELCOME50"] = True


def test_admin_deactivate_discount_success() -> None:
    reset_discount_state()
    res = update_discount_status("admin_1", "WELCOME50", False)
    assert "Success" in res
    assert DISCOUNT_STATUS["WELCOME50"] is False


def test_admin_activate_discount_success() -> None:
    reset_discount_state()
    DISCOUNT_STATUS["WELCOME50"] = False
    res = update_discount_status("admin_2", "WELCOME50", True)
    assert "Success" in res
    assert DISCOUNT_STATUS["WELCOME50"] is True


def test_admin_action_unauthorized_rejection() -> None:
    reset_discount_state()
    res = update_discount_status("customer_123", "WELCOME50", False)
    assert "Error" in res
    assert "is not authorized" in res
    assert DISCOUNT_STATUS["WELCOME50"] is True
