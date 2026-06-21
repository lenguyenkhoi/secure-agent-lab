# shopping-assistant/app/agent.py
from __future__ import annotations

from typing import Any

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import START, Edge, Workflow
from pydantic import BaseModel, Field, ValidationError

# Model initialization
model = Gemini(model="gemini-3.1-flash-lite")

# In-memory discount store
# DISCOUNT_STORE: maps code -> is_already_redeemed
DISCOUNT_STORE: dict[str, bool] = {"WELCOME50": False, "SUMMER20": False}

# DISCOUNT_STATUS: maps code -> is_active
DISCOUNT_STATUS: dict[str, bool] = {"WELCOME50": True, "SUMMER20": True}

# In-memory loyalty points store
LOYALTY_STORE: dict[str, int] = {}
PROCESSED_PURCHASES: set[str] = set()

# Mock admin users
ADMIN_USERS = {"admin_1", "admin_2"}

# Mock cart store
CART_STORE: dict[str, dict[str, Any]] = {
    "cart_1": {"user_id": "user_123", "items": ["shoes"], "processed": False},
    "cart_2": {"user_id": "user_456", "items": ["shirt"], "processed": True},
}


class DiscountRequest(BaseModel):
    code: str = Field(description="The discount code to redeem.")
    user_id: str = Field(description="The ID of the user requesting redemption.")


class AwardPointsRequest(BaseModel):
    user_id: str = Field(description="The ID of the user receiving points.")
    points: int = Field(
        description="The number of points to award. Must be positive.", gt=0
    )
    purchase_id: str = Field(description="The unique transaction ID for the purchase.")


class CheckoutRequest(BaseModel):
    cart_id: str = Field(description="The unique ID of the shopping cart.")
    user_id: str = Field(description="The ID of the user checking out.")
    discount_code: str | None = Field(
        default=None, description="The optional discount code to apply."
    )


class UpdateDiscountRequest(BaseModel):
    user_id: str = Field(description="The ID of the admin user.")
    code: str = Field(description="The discount code to update.")
    active: bool = Field(description="Whether the discount code is active.")


def redeem_discount(code: str, user_id: str) -> str:
    """Agent Tool: Redeem a single-use discount code for a user."""
    code_upper = code.strip().upper()
    if code_upper not in DISCOUNT_STORE:
        return "Error: Invalid discount code."
    if not DISCOUNT_STATUS.get(code_upper, False):
        return f"Error: Discount code {code_upper} is currently inactive."
    if DISCOUNT_STORE[code_upper]:
        return "Error: Discount code has already been redeemed."
    if not user_id or user_id.startswith("guest_"):
        return "Error: Registered user account required to redeem discounts."

    DISCOUNT_STORE[code_upper] = True
    return (
        f"Success: Discount code {code_upper} redeemed successfully for user {user_id}."
    )


def award_loyalty_points(user_id: str, points: int, purchase_id: str) -> str:
    """Agent Tool: Award loyalty points to a registered user after a successful purchase."""
    try:
        AwardPointsRequest(user_id=user_id, points=points, purchase_id=purchase_id)
    except ValidationError as e:
        return f"Error: Invalid input: {e}"

    if not user_id or user_id.startswith("guest_"):
        return "Error: Registered user account required to award loyalty points."

    if purchase_id in PROCESSED_PURCHASES:
        return f"Error: Purchase {purchase_id} has already been processed."

    PROCESSED_PURCHASES.add(purchase_id)
    current_points = LOYALTY_STORE.get(user_id, 0)
    LOYALTY_STORE[user_id] = current_points + points
    return f"Success: Awarded {points} loyalty points to user {user_id} for purchase {purchase_id}."


def process_cart_checkout(
    cart_id: str, user_id: str, discount_code: str | None = None
) -> str:
    """Agent Tool: Check out a shopping cart, applying an optional discount code."""
    try:
        CheckoutRequest(cart_id=cart_id, user_id=user_id, discount_code=discount_code)
    except ValidationError as e:
        return f"Error: Invalid input: {e}"

    if cart_id not in CART_STORE:
        return f"Error: Cart {cart_id} does not exist."

    cart = CART_STORE[cart_id]

    # Verify Cart Ownership
    if cart["user_id"] != user_id:
        return f"Error: User {user_id} does not own cart {cart_id}."

    # Verify Double Checkout
    if cart["processed"]:
        return f"Error: Cart {cart_id} has already been processed."

    # Process Discount
    if discount_code:
        discount_res = redeem_discount(discount_code, user_id)
        if discount_res.startswith("Error"):
            return f"Error applying discount: {discount_res}"

    # Finalize checkout
    cart["processed"] = True
    return f"Success: Cart {cart_id} checked out successfully for user {user_id}."


def update_discount_status(user_id: str, code: str, active: bool) -> str:
    """Agent Tool: Allows administrators to activate or deactivate discount codes."""
    try:
        UpdateDiscountRequest(user_id=user_id, code=code, active=active)
    except ValidationError as e:
        return f"Error: Invalid input: {e}"

    # Admin check
    if user_id not in ADMIN_USERS:
        return f"Error: User {user_id} is not authorized to manage discount codes."

    code_upper = code.strip().upper()
    DISCOUNT_STATUS[code_upper] = active
    if code_upper not in DISCOUNT_STORE:
        DISCOUNT_STORE[code_upper] = False  # Initialize if new

    status_str = "activated" if active else "deactivated"
    return f"Success: Discount code {code_upper} has been {status_str}."


shopping_agent = LlmAgent(
    name="ShoppingHelper",
    model=model,
    instruction=(
        "You are a helpful shopping assistant. Use your tools to redeem discount codes, "
        "award loyalty points, checkout shopping carts, and manage discount code statuses."
    ),
    tools=[
        redeem_discount,
        award_loyalty_points,
        process_cart_checkout,
        update_discount_status,
    ],
)

root_workflow = Workflow(
    name="shopping_assistant_workflow",
    edges=[Edge(from_node=START, to_node=shopping_agent)],
)

# Compatibility alias for integration tests
root_agent = root_workflow

app = App(name="shopping_assistant", root_agent=root_workflow)
