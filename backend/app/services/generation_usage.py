"""A successful generation outlives its roster. Never bill from roster counts."""
import asyncio
import time
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app import config
from app.services import billing


def imported(row):
    return bool(row.get("historical") or row.get("source_import") or row.get("source_sheet")
                or str(row.get("roster_id", "")).startswith("hist_")
                or str(row.get("version", "")).endswith("-hist"))


def generated(row):
    return bool(row and not imported(row) and isinstance(row.get("generated_shifts"), list))


def request_details(payload, department):
    return {"week_start": payload.week_start, "department": department,
            "keep_pinned": payload.keep_pinned, "only_day": payload.only_day}


async def _publish(scope, entry, roster):
    # Standalone MongoDB has no multi-document transaction. A worker that slept
    # past expiry must not publish after its place has gone to someone else.
    rid = {"roster_id": entry["roster_id"]}
    staged = {**rid, "generation_pending": True}
    ledger = scope.generation_usage
    claimed = await ledger.update_one({**rid, "pending": True}, {"saved": True})
    if not claimed and not await ledger.find_one({**rid, "saved": True}):
        await scope.rosters.delete_one(staged)
        raise HTTPException(409, {"message": "Reservation expired. Please retry.", "retryable": True})
    await scope.rosters.update_one(staged, {}, unset=("generation_pending",))
    await ledger.update_one({**rid, "pending": True}, {"pending": False})
    roster.pop("generation_pending", None)
    return roster


async def _recover(scope, entry):
    # An interruption at either side of the insert is recoverable on the
    # next read. Never expire a saved receipt, even if its roster was removed.
    rid = {"roster_id": entry["roster_id"]}
    roster = await scope.rosters.find_one({**rid, "generation_pending": {"$in": [None, True]}})
    if roster:
        return await _publish(scope, entry, roster)
    if entry.get("saved"):
        await scope.generation_usage.update_one(rid, {"pending": False})
    elif time.time() - entry["reserved_at"] > 300:
        await scope.generation_usage.delete_one({**rid, "pending": True, "saved": {"$ne": True}})
    return None


async def usage(scope):
    ledger = scope.generation_usage
    async for entry in ledger.stream({"pending": True}):
        await _recover(scope, entry)
    pro = await billing.has_pro(scope.user["user_id"])
    limit = config.FREE_PLAN_ROSTER_LIMIT
    used = await ledger.count({"slot": {"$exists": True}, "pending": False})
    limited = config.BILLING_ENFORCED and not pro
    return {"enforced": config.BILLING_ENFORCED, "pro": pro, "limit": limit,
            "used": used, "remaining": max(0, limit - used) if limited else None,
            "can_generate": not limited or used < limit}


def exhausted(state):
    raise HTTPException(402, {
        "message": f"All {state['limit']} free generations used. Upgrade to Pro to generate more.",
        "reasons": [], "usage": state,
    })


async def replay(scope, operation, details):
    # Resolve retries before checking remaining credit or the current approval.
    for _ in range(10):
        entry = await scope.generation_usage.find_one({"operation": operation})
        if not entry:
            return None
        if entry["request"] != details:
            raise HTTPException(409, "That generation key belongs to a different request.")
        if not entry["pending"]:
            saved = await scope.rosters.find_one({"roster_id": entry["roster_id"]})
            if not saved:
                raise HTTPException(410, "The original draft was removed. This request cannot run again.")
            return saved
        saved = await _recover(scope, entry)
        if saved:
            return saved
        await asyncio.sleep(0.05)
    raise HTTPException(409, {"message": "Generation is still in progress. Retry this request.",
                              "retryable": True})


async def reserve(scope, operation, details, charge):
    """Claim the operation and its optional numbered place in ONE unique insert."""
    ledger = scope.generation_usage
    entry = {"operation": operation, "request": details, "roster_id": f"rst_{uuid.uuid4().hex[:12]}",
             "pending": True, "reserved_at": time.time(), "created_at": datetime.now(timezone.utc).isoformat()}
    for slot in (range(config.FREE_PLAN_ROSTER_LIMIT) if charge else [None]):
        if slot is not None:
            entry["slot"] = slot
        try:
            await ledger.insert(entry)
            return entry, None
        except DuplicateKeyError:
            saved = await replay(scope, operation, details)
            if saved:
                return None, saved
    else:
        state = await usage(scope)
        if not state["can_generate"]:
            exhausted(state)
        raise HTTPException(409, {"message": "Another generation is in progress. Please retry.",
                                  "retryable": True})


async def release(scope, entry):
    ledger = scope.generation_usage
    await ledger.delete_one({"roster_id": entry["roster_id"], "pending": True,
                             "saved": {"$ne": True}})


async def save(scope, draft, entry):
    try:
        roster = await scope.rosters.insert({**draft, "generation_pending": True})
    except Exception:
        # An acknowledgement can be lost even when the write succeeded.
        roster = await _recover(scope, entry)
        if not roster:
            await release(scope, entry)
            raise
        return roster
    return await _publish(scope, entry, roster)
