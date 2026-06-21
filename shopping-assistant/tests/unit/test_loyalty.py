from shopping_assistant.agent import (
    LOYALTY_STORE,
    PROCESSED_PURCHASES,
    award_loyalty_points,
)


def reset_loyalty_state() -> None:
    LOYALTY_STORE.clear()
    PROCESSED_PURCHASES.clear()


def test_award_loyalty_points_success() -> None:
    reset_loyalty_state()
    res = award_loyalty_points("user_123", 100, "TXN_ABC")
    assert "Success" in res
    assert LOYALTY_STORE["user_123"] == 100
    assert "TXN_ABC" in PROCESSED_PURCHASES


def test_award_loyalty_points_duplicate_blocked() -> None:
    reset_loyalty_state()
    res1 = award_loyalty_points("user_123", 100, "TXN_ABC")
    assert "Success" in res1

    res2 = award_loyalty_points("user_123", 50, "TXN_ABC")
    assert "Error" in res2
    assert "already been processed" in res2
    assert LOYALTY_STORE["user_123"] == 100


def test_award_loyalty_points_guest_blocked() -> None:
    reset_loyalty_state()
    res = award_loyalty_points("guest_user", 100, "TXN_ABC")
    assert "Error" in res
    assert "Registered user account required" in res
    assert "guest_user" not in LOYALTY_STORE


def test_award_loyalty_points_invalid_points_blocked() -> None:
    reset_loyalty_state()
    res = award_loyalty_points("user_123", -50, "TXN_ABC")
    assert "Error" in res
    assert "Invalid input" in res
    assert "user_123" not in LOYALTY_STORE
