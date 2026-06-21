from shopping_assistant.agent import (
    DISCOUNT_STATUS,
    DISCOUNT_STORE,
    redeem_discount,
)


def reset_discount_state() -> None:
    DISCOUNT_STORE.clear()
    DISCOUNT_STORE["WELCOME50"] = False
    DISCOUNT_STORE["SUMMER20"] = False
    DISCOUNT_STATUS.clear()
    DISCOUNT_STATUS["WELCOME50"] = True
    DISCOUNT_STATUS["SUMMER20"] = True


def test_redeem_discount_success() -> None:
    reset_discount_state()
    res = redeem_discount("WELCOME50", "user_123")
    assert "Success" in res
    assert DISCOUNT_STORE["WELCOME50"] is True


def test_redeem_discount_invalid_code() -> None:
    reset_discount_state()
    res = redeem_discount("INVALID_CODE", "user_123")
    assert "Error" in res
    assert "Invalid discount code" in res


def test_redeem_discount_inactive_code() -> None:
    reset_discount_state()
    DISCOUNT_STATUS["WELCOME50"] = False
    res = redeem_discount("WELCOME50", "user_123")
    assert "Error" in res
    assert "currently inactive" in res
    assert DISCOUNT_STORE["WELCOME50"] is False


def test_redeem_discount_already_redeemed() -> None:
    reset_discount_state()
    redeem_discount("WELCOME50", "user_123")
    res = redeem_discount("WELCOME50", "user_123")
    assert "Error" in res
    assert "already been redeemed" in res


def test_redeem_discount_guest_blocked() -> None:
    reset_discount_state()
    res1 = redeem_discount("WELCOME50", "guest_user")
    assert "Error" in res1
    assert "Registered user account required" in res1

    res2 = redeem_discount("WELCOME50", "")
    assert "Error" in res2
    assert "Registered user account required" in res2
    assert DISCOUNT_STORE["WELCOME50"] is False
