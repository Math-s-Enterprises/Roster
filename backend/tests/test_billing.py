"""Only settled and current subscriptions unlock generation."""
import asyncio
import time
from types import SimpleNamespace

import pytest
import stripe

from app import config, db
from app.services import billing
from tests.test_api import auth, register, _future_monday


@pytest.fixture
def checkout(client, monkeypatch):
    token = register(client)
    uid = client.get("/api/auth/me", headers=auth(token)).json()["user_id"]
    asyncio.run(db.payment_transactions.insert_one({
        "user_id": uid, "session_id": "cs_1", "lookup_key": "roster_pro_monthly",
        "status": "initiated", "payment_status": "pending",
    }))
    monkeypatch.setattr(config, "STRIPE_ENABLED", True)
    monkeypatch.setattr(config, "STRIPE_WEBHOOK_SECRET", "test")
    monkeypatch.setattr(config, "BILLING_ENFORCED", True)
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 0)
    session = dict(id="cs_1", status="complete", payment_status="unpaid",
                   subscription="sub_1", payment_intent=None)
    line = {"period": {"end": int(time.time()) + 3600}, "subscription": "sub_1"}
    subscription = dict(id="sub_1", status="active",
                        latest_invoice={"status": "paid", "lines": {"data": [line]}})
    monkeypatch.setattr(stripe.checkout.Session, "retrieve",
                        lambda sid: stripe.checkout.Session.construct_from(session, "test"))
    monkeypatch.setattr(stripe.Subscription, "retrieve",
                        lambda sid, **kw: stripe.Subscription.construct_from(subscription, "test"))

    def send(kind, obj):
        event = stripe.Event.construct_from({"type": kind, "data": {"object": obj}}, "test")
        monkeypatch.setattr(stripe.Webhook, "construct_event", lambda *args: event)
        assert client.post("/api/stripe/webhook").status_code == 200

    return auth(token), session, subscription, send


def pro(client, headers):
    return client.get("/api/auth/me", headers=headers).json()["pro"]


def generate(client, headers):
    return client.post("/api/roster/generate", json={"week_start": _future_monday()},
                       headers=headers).status_code


def test_complete_without_payment_stays_pending(client, checkout):
    headers, session, _, send = checkout
    result = client.get("/api/payments/status/cs_1", headers=headers)
    assert result.json()["payment_status"] == "pending"
    send("checkout.session.completed", session)
    send("checkout.session.completed", {"id": "cs_1", "subscription": "sub_1"})
    assert not pro(client, headers)
    assert generate(client, headers) == 402


def test_delayed_payment_replays_and_failure(client, checkout):
    headers, session, _, send = checkout
    send("checkout.session.completed", session)
    session["payment_status"] = "paid"
    send("checkout.session.async_payment_succeeded", session)
    send("checkout.session.async_payment_succeeded", session)
    assert pro(client, headers)
    record = asyncio.run(db.payment_transactions.find_one({"session_id": "cs_1"}))
    assert record["revision"] == 1
    send("checkout.session.async_payment_failed", session)
    send("checkout.session.completed", session)
    assert not pro(client, headers)


def test_paid_term_renewal_and_expiry_at_generation(client, checkout, monkeypatch):
    headers, session, sub, send = checkout
    session["payment_status"] = "paid"
    assert client.get("/api/payments/status/cs_1", headers=headers).json()["payment_status"] == "paid"
    assert pro(client, headers)
    line = sub["latest_invoice"]["lines"]["data"][0]
    original_end = line["period"]["end"]
    line["period"]["end"] += 3600
    line["parent"] = {"subscription_item_details": {"subscription": line.pop("subscription")}}
    invoice = {"parent": {"subscription_details": {"subscription": "sub_1"}}}
    send("invoice.paid", invoice)
    sub["cancel_at_period_end"] = True
    send("customer.subscription.updated", sub)
    monkeypatch.setattr(billing, "time", SimpleNamespace(time=lambda: original_end))
    assert pro(client, headers)
    assert generate(client, headers) != 402
    sub.update(status="past_due", latest_invoice={"status": "open"})
    send("invoice.payment_failed", invoice)
    monkeypatch.setattr(billing, "time", SimpleNamespace(time=lambda: original_end + 3600))
    send("invoice.paid", invoice)
    assert not pro(client, headers)
    assert generate(client, headers) == 402


def test_legacy_pro_flag_and_unsettled_purchase_do_not_grant_access(client, checkout):
    headers, _, _, _ = checkout
    asyncio.run(db.users.update_one({}, {"$set": {"pro": True}}))
    asyncio.run(db.payment_transactions.update_one({}, {"$set": {"payment_status": "paid"}}))
    assert not pro(client, headers)
    assert generate(client, headers) == 402


def test_payment_and_cancellation_follow_the_same_subscription(client, checkout):
    headers, session, sub, send = checkout
    session["payment_status"] = "paid"
    send("checkout.session.completed", session)
    assert pro(client, headers)
    sub["status"] = "canceled"
    send("customer.subscription.deleted", sub)
    send("checkout.session.completed", session)
    assert not pro(client, headers)
    assert generate(client, headers) == 402


def test_current_subscription_item_can_shorten_a_previously_paid_term(client, checkout):
    headers, session, sub, send = checkout
    session["payment_status"] = "paid"
    send("checkout.session.completed", session)
    assert pro(client, headers)
    sub["items"] = {"data": [{"current_period_end": int(time.time()) - 1}]}
    send("customer.subscription.updated", sub)
    assert not pro(client, headers)


def test_unsigned_notifications_cannot_grant_access(client, checkout):
    headers, session, _, _ = checkout
    session["payment_status"] = "paid"
    event = {"type": "checkout.session.completed", "data": {"object": session}}
    assert client.post("/api/stripe/webhook", json=event).status_code == 400
    assert not pro(client, headers)


def test_restoring_a_closed_account_does_not_restore_canceled_pro(client, checkout, monkeypatch):
    headers, session, _, send = checkout
    session["payment_status"] = "paid"
    send("checkout.session.completed", session)
    assert pro(client, headers)
    canceled = []
    monkeypatch.setattr(stripe.Subscription, "cancel", canceled.append)
    credentials = {"email": "owner@example.com", "password": "password123"}
    closed = client.post("/api/auth/delete-account", headers=headers, json={
        "confirm_email": credentials["email"], "password": credentials["password"],
    })
    assert closed.status_code == 200
    assert canceled == ["sub_1"]
    assert client.get("/api/auth/me", headers=headers).status_code == 401
    send("checkout.session.completed", session)
    send("customer.subscription.updated", {"id": "sub_1"})
    restored = client.post("/api/auth/login", json=credentials).json()
    assert restored["restored"] is True
    assert restored["user"]["pro"] is False
    assert generate(client, auth(restored["token"])) == 402
