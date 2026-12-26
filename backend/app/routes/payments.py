"""Stripe checkout, payer status polling and signed lifecycle notifications."""
import logging
from datetime import datetime, timezone
from typing import Any, Dict

import stripe
from fastapi import APIRouter, HTTPException, Request, status

from app import config, db
from app.models import CheckoutRequest
from app.security import CurrentUser
from app.services import billing
from app.tenancy import ShopScope, CurrentScope

log = logging.getLogger("roster.payments")
router = APIRouter(tags=["payments"])

if config.STRIPE_ENABLED:
    stripe.api_key = config.STRIPE_SECRET_KEY


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _require_stripe() -> None:
    if not config.STRIPE_ENABLED:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Billing is not configured. Set STRIPE_SECRET_KEY in backend/.env.",
        )


@router.post("/payments/checkout")
async def create_checkout(payload: CheckoutRequest, scope: ShopScope = CurrentScope):
    _require_stripe()
    if payload.lookup_key not in billing.PRO_PLANS:
        raise HTTPException(400, "Unknown Pro plan.")

    prices = stripe.Price.list(lookup_keys=[payload.lookup_key], active=True, limit=1).data
    if not prices:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"No active price found for '{payload.lookup_key}'. Run setup_stripe.py first.",
        )
    price = prices[0]
    if not price.recurring:
        raise HTTPException(400, "This plan needs a recurring price.")

    # Only the path is taken from the client; the origin is not trusted for
    # anything except returning the user to their own app.
    session_args: Dict[str, Any] = {
        "line_items": [{"price": price.id, "quantity": payload.quantity}],
        "mode": "subscription",
        "success_url": f"{payload.origin_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
        "cancel_url": f"{payload.origin_url}/payment/cancel",
        "metadata": {"user_id": scope.user["user_id"], "lookup_key": payload.lookup_key},
    }

    try:
        session = stripe.checkout.Session.create(
            **session_args, automatic_tax={"enabled": True},
            billing_address_collection="required",
        )
    except stripe.error.StripeError as exc:
        log.error("Stripe checkout failed: %s", exc)
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"Could not start checkout: {exc}")

    await db.payment_transactions.insert_one({
        "session_id": session.id,
        "user_id": scope.user["user_id"],
        "lookup_key": payload.lookup_key,
        "amount": (price.unit_amount or 0) * payload.quantity,
        "currency": price.currency,
        "status": "initiated",
        "payment_status": "pending",
        "created_at": _now(),
        "updated_at": _now(),
    })
    return {"checkout_url": session.url, "session_id": session.id}


@router.get("/payments/status/{session_id}")
async def payment_status(session_id: str, user=CurrentUser):
    record = await db.payment_transactions.find_one({"session_id": session_id}, {"_id": 0})
    if not record:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Payment session not found")

    # Only the payer may read a session's status - otherwise anyone holding
    # a session ID could probe another customer's payment state.
    if record.get("user_id") != user["user_id"]:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not your payment session")

    if (config.STRIPE_ENABLED and "paid_until" not in record
            and record["status"] not in ("failed", "expired")):
        try:
            await billing.refresh_checkout(session_id)
            record = await db.payment_transactions.find_one({"session_id": session_id})
        except stripe.error.StripeError as exc:
            log.warning("Could not refresh session %s: %s", session_id, exc)

    return {
        "session_id": record["session_id"],
        "status": record["status"],
        "payment_status": ("pending" if record["payment_status"] == "paid"
                           and "paid_until" not in record else record["payment_status"]),
    }


@router.post("/stripe/webhook", include_in_schema=False)
async def stripe_webhook(request: Request):
    """Stripe's server-to-server payment notifications.

    Unauthenticated by necessity - Stripe cannot present a user's token - so
    the signature check IS the authentication. Without a configured
    STRIPE_WEBHOOK_SECRET this endpoint is refused outright rather than
    trusting unsigned input.
    """
    if not config.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "Webhook secret is not configured"
        )

    payload = await request.body()
    signature = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(
            payload, signature, config.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid signature")

    obj, event_type = billing.as_dict(event["data"]["object"]), event["type"]
    if event_type in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        await billing.confirm_checkout(obj)
    elif event_type in ("checkout.session.async_payment_failed", "checkout.session.expired"):
        state = "failed" if event_type.endswith("failed") else "expired"
        await db.payment_transactions.update_one(
            {"session_id": obj["id"]},
            {"$set": {"status": state, "payment_status": state,
                      "paid_until": 0, "updated_at": _now()}, "$inc": {"revision": 1}},
        )
    elif event_type == "customer.subscription.deleted":
        await db.payment_transactions.update_one(
            {"stripe_subscription_id": obj["id"]},
            {"$set": {"subscription_status": "canceled", "paid_until": 0},
             "$inc": {"revision": 1}},
        )
    elif event_type in ("customer.subscription.updated", "customer.subscription.paused",
                        "customer.subscription.resumed"):
        await billing.refresh_subscription(obj["id"])
    elif event_type in ("invoice.paid", "invoice.payment_succeeded", "invoice.payment_failed",
                        "invoice.voided", "invoice.marked_uncollectible"):
        details = (obj.get("parent") or {}).get("subscription_details") or {}
        subscription_id = obj.get("subscription") or details.get("subscription")
        if subscription_id:
            await billing.refresh_subscription(subscription_id)

    return {"status": "ok"}
