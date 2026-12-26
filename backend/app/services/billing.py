"""One entitlement per checkout. A second subscription can outlive the first."""
import logging
import time
from datetime import datetime, timezone

import stripe
from starlette.concurrency import run_in_threadpool

from app import config, db

PRO_PLANS = ("roster_pro_monthly", "roster_pro_yearly")
log = logging.getLogger("roster.billing")


def as_dict(obj):
    # Newer Stripe SDK objects no longer inherit dict or support .get().
    return obj.to_dict() if hasattr(obj, "to_dict") else obj


def _paid_line_end(line, subscription_id):
    details = (line.get("parent") or {}).get("subscription_item_details") or {}
    if (line.get("subscription") or details.get("subscription")) != subscription_id:
        return 0
    return line["period"]["end"]


def _subscription_state(subscription, previous_end):
    status = subscription["status"]
    paid_until = 0
    if status in ("active", "past_due"):
        # An unpaid renewal may advance current_period_end. Only a paid
        # invoice can extend the last confirmed term.
        paid_until = previous_end
        invoice = subscription.get("latest_invoice") or {}
        if status == "active" and invoice.get("status") == "paid":
            for line in invoice["lines"]["data"]:
                paid_until = max(paid_until, _paid_line_end(line, subscription["id"]))
        # Roster sells a single recurring item. Stripe versions expose
        # its term either on the subscription or on the item itself.
        cutoffs = [subscription.get("cancel_at"), subscription.get("current_period_end")]
        cutoffs.extend(item.get("current_period_end")
                       for item in subscription.get("items", {}).get("data", []))
        for cutoff in cutoffs:
            if cutoff:
                paid_until = min(paid_until, cutoff)
    return {"subscription_status": status, "paid_until": paid_until}


async def refresh_subscription(subscription_id):
    # Stripe can deliver the same events out of order. Always read current
    # state, and retry a concurrent write with a fresh snapshot.
    for _ in range(3):
        record = await db.payment_transactions.find_one({
            "stripe_subscription_id": subscription_id, "payment_status": "paid",
            "checkout_verified": True,
            "subscription_status": {"$ne": "canceled"},
        })
        if not record:
            return
        subscription = await run_in_threadpool(
            stripe.Subscription.retrieve, subscription_id, expand=["latest_invoice"],
        )
        state = _subscription_state(as_dict(subscription), record.get("paid_until", 0))
        result = await db.payment_transactions.update_one(
            {"_id": record["_id"], "payment_status": "paid",
             "revision": record.get("revision")},
            {"$set": state, "$inc": {"revision": 1}},
        )
        if result.matched_count:
            return
    raise RuntimeError("Concurrent subscription changes, retry webhook")


async def confirm_checkout(session):
    session = as_dict(session)
    subscription_id = session.get("subscription")
    if session.get("payment_status") != "paid" or not subscription_id:
        return
    record = await db.payment_transactions.find_one_and_update(
        {"session_id": session["id"], "lookup_key": {"$in": PRO_PLANS},
         "payment_status": {"$nin": ["failed", "expired"]},
         "paid_until": {"$exists": False}},
        {"$set": {"status": "completed", "payment_status": "paid", "checkout_verified": True,
                  "stripe_subscription_id": subscription_id,
                  "updated_at": datetime.now(timezone.utc).isoformat()}},
    )
    if record:
        await refresh_subscription(subscription_id)


async def refresh_checkout(session_id):
    session = await run_in_threadpool(stripe.checkout.Session.retrieve, session_id)
    if as_dict(session).get("payment_status") != "paid":
        await db.payment_transactions.update_one(
            {"session_id": session_id, "payment_status": "paid",
             "checkout_verified": {"$ne": True}},
            {"$set": {"payment_status": "pending", "status": "initiated"}},
        )
        return
    await confirm_checkout(session)


async def has_pro(user_id):
    transactions = {"user_id": user_id, "lookup_key": {"$in": PRO_PLANS},
                    "payment_status": "paid"}
    # Recheck historical "paid" rows once, including rows marked paid by
    # the old completion shortcut. A bare users.pro flag proves nothing.
    if config.STRIPE_ENABLED:
        async for record in db.payment_transactions.find(
            {**transactions, "paid_until": {"$exists": False}}
        ):
            try:
                await refresh_checkout(record["session_id"])
            except stripe.error.StripeError:
                log.warning("Could not verify historical payment")
    return await db.payment_transactions.find_one({
        **transactions, "checkout_verified": True, "stripe_subscription_id": {"$type": "string"},
        "subscription_status": {"$in": ["active", "past_due"]},
        "paid_until": {"$gt": time.time()},
    }, {"_id": 1}) is not None
