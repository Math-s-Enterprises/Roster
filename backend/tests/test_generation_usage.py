"""Exercise the API against a fresh in-memory store, including real unique indexes."""
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pytest

from app import config, db
from app.routes import imports, rosters
from app.services import generation_usage as meter
from app.tenancy import ScopedCollection
from ml.migrate_generation_usage import migrate
from tests.test_api import EMPLOYEE, auth, register, _future_monday, _seed_imported_week


@pytest.fixture
def free(client, monkeypatch):
    monkeypatch.setattr(config, "BILLING_ENFORCED", True)
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 2)
    token = register(client)
    assert client.post("/api/employees", headers=auth(token), json=EMPLOYEE).status_code == 201
    return token


def post(client, token, key, **options):
    headers = auth(token)
    if key:
        headers["Idempotency-Key"] = key
    return client.post("/api/roster/generate", headers=headers,
                       json={"week_start": _future_monday(), **options})


def state(client, token):
    return client.get("/api/roster/usage", headers=auth(token)).json()


def _batch(client, free, count):
    headers = auth(free)
    shop = client.get("/api/shop", headers=headers).json()["shop_id"]
    weeks = [{"week_start": (date(2022, 1, 3) + timedelta(weeks=i)).isoformat(),
              "employees": [{"name": EMPLOYEE["name"]}],
              "shifts": [{"employee_name": EMPLOYEE["name"], "day": "mon",
                          "start": "09:00", "end": "17:00"}]} for i in range(count)]
    asyncio.run(db.roster_imports.insert_one({"shop_id": shop, "import_id": "batch",
                                             "filename": "weeks.csv", "weeks": weeks}))
    result = client.post("/api/imports/batch/commit", json={}, headers=headers)
    assert result.json()["weeks_imported"] == count
    return headers


def test_100_imports_bulk_removal_and_restoration_never_touch_credit(client, free):
    headers = _batch(client, free, 100)
    assert state(client, free)["remaining"] == 2
    assert post(client, free, "first").status_code == 200
    history = client.get("/api/imports/history", headers=headers).json()
    assert len(history) == 100
    for row in history:
        assert client.delete("/api/imports/history/" + row["roster_id"], headers=headers).status_code == 200
    assert state(client, free)["remaining"] == 1
    for row in history:
        restored = client.post("/api/imports/removed/restore", headers=headers,
                               json={"import_id": "batch", "week_start": row["week_start"]})
        assert restored.status_code == 200
    assert len(client.get("/api/imports/history", headers=headers).json()) == 100
    assert state(client, free)["remaining"] == 1


def test_overlapping_removals_and_restores_keep_each_week_independent(client, free, monkeypatch):
    headers = _batch(client, free, 3)
    history = client.get("/api/imports/history", headers=headers).json()
    original = ScopedCollection.find_one

    def overlap(action, rows):
        # Both workers read the same upload before making any change.
        gate = asyncio.Event()
        reads = 0

        async def snapshot(self, *args, **kwargs):
            nonlocal reads
            record = await original(self, *args, **kwargs)
            if self._collection is db.roster_imports:
                reads += 1
                if reads == 2:
                    gate.set()
                await asyncio.wait_for(gate.wait(), timeout=6)
            return record

        with monkeypatch.context() as patch, ThreadPoolExecutor(2) as pool:
            patch.setattr(ScopedCollection, "find_one", snapshot)
            assert [r.status_code for r in pool.map(action, rows)] == [200, 200]

    def remove(row):
        return client.delete("/api/imports/history/" + row["roster_id"], headers=headers)

    def restore(row):
        return client.post("/api/imports/removed/restore", headers=headers,
                           json={"import_id": "batch", "week_start": row["week_start"]})

    assert restore(history[0]).status_code == 409
    overlap(remove, history[:2])
    assert remove(history[2]).status_code == 200
    assert len(client.get("/api/imports/removed", headers=headers).json()) == 3
    overlap(restore, history[:2])
    record = asyncio.run(db.roster_imports.find_one({"import_id": "batch"}))
    assert [n["week_start"] for n in record["removed_weeks"]] == [history[2]["week_start"]]
    assert state(client, free)["used"] == 0


def test_restore_claim_blocks_duplicate_work_and_releases_after_failure(client, free, monkeypatch):
    headers = _batch(client, free, 1)
    row, = client.get("/api/imports/history", headers=headers).json()
    body = {"import_id": "batch", "week_start": row["week_start"]}
    endpoint = "/api/imports/removed/restore"
    assert client.delete("/api/imports/history/" + row["roster_id"], headers=headers).status_code == 200
    started, finish = asyncio.Event(), asyncio.Event()
    calls = []

    async def interrupted(*args):
        calls.append(1)
        if len(calls) == 1:
            started.set()
            await asyncio.wait_for(finish.wait(), timeout=6)
        raise RuntimeError("interrupted")

    async def wait_started():
        await asyncio.wait_for(started.wait(), timeout=6)

    with monkeypatch.context() as patch, ThreadPoolExecutor(1) as pool:
        patch.setattr(imports, "_restore_week", interrupted)
        first = pool.submit(client.post, endpoint, headers=headers, json=body)
        client.portal.call(wait_started)
        try:
            assert client.post(endpoint, headers=headers, json=body).status_code == 409
        finally:
            client.portal.call(finish.set)
        with pytest.raises(RuntimeError, match="interrupted"):
            first.result()
    assert len(calls) == 1
    assert client.post(endpoint, headers=headers, json=body).status_code == 200
    assert state(client, free)["remaining"] == 2


def test_reupload_racing_restore_can_only_write_one_history_week(client, free, monkeypatch):
    headers = _batch(client, free, 1)
    row, = client.get("/api/imports/history", headers=headers).json()
    body = {"import_id": "batch", "week_start": row["week_start"]}
    endpoint = "/api/imports/removed/restore"
    assert client.delete("/api/imports/history/" + row["roster_id"], headers=headers).status_code == 200
    write = imports._write_week

    async def raced(scope, week, names, source, department):
        await write(scope, week, names, "reupload", department)
        return await write(scope, week, names, source, department)

    monkeypatch.setattr(imports, "_write_week", raced)
    assert client.post(endpoint, headers=headers, json=body).status_code == 409
    assert len(client.get("/api/imports/history", headers=headers).json()) == 1
    assert state(client, free)["used"] == 0


def test_restore_needs_committed_removal_and_recovers_expired_legacy_claim(client, free):
    headers = _batch(client, free, 1)
    row, = client.get("/api/imports/history", headers=headers).json()
    body = {"import_id": "batch", "week_start": row["week_start"]}
    endpoint = "/api/imports/removed/restore"
    assert client.delete("/api/imports/history/" + row["roster_id"], headers=headers).status_code == 200

    def change(**values):
        asyncio.run(db.roster_imports.update_one({"import_id": "batch"}, {"$set": values}))

    change(removed_weeks=[])
    assert client.post(endpoint, headers=headers, json=body).status_code == 409
    change(removed_weeks=[{"week_start": row["week_start"]}], committed=False)
    assert client.post(endpoint, headers=headers, json=body).status_code == 409
    change(committed=True, restoring={"0": 1})
    assert client.post(endpoint, headers=headers, json=body).status_code == 200
    assert state(client, free)["used"] == 0


def test_regeneration_counts_but_retries_and_deletion_cannot_change_credit(client, free):
    assert post(client, free, None).status_code == 422
    first = post(client, free, "one").json()
    assert post(client, free, "one").json()["roster_id"] == first["roster_id"]
    assert post(client, free, "one", week_start="2033-01-03").status_code == 409
    assert post(client, free, "two").json()["roster_id"] != first["roster_id"]
    assert post(client, free, "one").status_code == 200
    assert asyncio.run(db.rosters.delete_many({})).deleted_count == 2
    assert post(client, free, "one").status_code == 410
    denied = post(client, free, "three")
    assert denied.status_code == 402
    assert denied.json()["detail"]["usage"] == state(client, free) == {
        "limit": 2, "used": 2, "remaining": 0, "can_generate": False, "enforced": True, "pro": False}


def test_groups_share_one_allowance_but_shops_and_operation_keys_are_isolated(client, free):
    headers = auth(free)
    client.put("/api/shop", headers=headers, json={"departments": ["Shop Floor", "Deli"]})
    staff = {**EMPLOYEE, "name": "Pat", "email": "pat@example.com", "departments": ["Deli"]}
    assert client.post("/api/employees", headers=headers, json=staff).status_code == 201
    first = post(client, free, "one", department="Shop Floor").json()
    assert post(client, free, "one", department="Deli").status_code == 409
    assert post(client, free, "fake", department="Deli", keep_pinned=True, only_day="mon").status_code == 409
    assert post(client, free, "two", department="Deli").status_code == 200
    assert post(client, free, "three", department="Shop Floor").status_code == 402
    other = register(client, "other@example.com")
    client.post("/api/employees", headers=auth(other), json=EMPLOYEE)
    assert state(client, other)["remaining"] == 2
    assert post(client, other, "one").json()["roster_id"] != first["roster_id"]
    assert state(client, other)["remaining"] == 1
    assert state(client, free)["remaining"] == 0


def test_rebalance_requires_a_generated_draft_and_actual_locks(client, free, monkeypatch):
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 1)
    assert post(client, free, "bad", only_day="wed").status_code == 422
    assert post(client, free, "bad", keep_pinned=True).status_code == 409
    draft = post(client, free, "generate").json()
    assert post(client, free, "no-pins", keep_pinned=True).status_code == 409
    rid = draft["roster_id"]
    endpoint = "/api/rosters/" + rid
    headers = auth(free)
    shift = draft["shifts"][0]
    edit = {"employee_id": shift["employee_id"], "day": "mon", "start": "10:00", "end": "14:00"}
    assert client.put(endpoint, headers=headers, json={"shifts": [edit]}).status_code == 200
    week = post(client, free, "week", keep_pinned=True)
    assert week.status_code == 200
    day = post(client, free, "day", keep_pinned=True, only_day="wed")
    assert day.status_code == 200
    assert any(s["day"] == "mon" and s["start"] == "10:00" for s in day.json()["shifts"])
    approved = client.post(endpoint + "/approve?acknowledge_gaps=true", headers=headers)
    assert approved.status_code == 200
    assert post(client, free, "blocked", keep_pinned=True, only_day="sat").status_code == 409
    assert client.post(endpoint + "/unapprove", headers=headers).status_code == 200
    assert state(client, free)["used"] == 1


def test_reopened_import_cannot_be_a_free_generation(client, free):
    rid = _seed_imported_week(client, free, _future_monday())
    assert client.post(f"/api/rosters/{rid}/unapprove", headers=auth(free)).status_code == 200
    assert post(client, free, "day", keep_pinned=True, only_day="mon").status_code == 409
    assert state(client, free)["used"] == 0


def test_approved_week_is_refused_before_any_solve_or_credit_use(client, free, monkeypatch):
    draft = post(client, free, "first").json()
    path = "/api/rosters/" + draft["roster_id"] + "/approve?acknowledge_gaps=true"
    assert client.post(path, headers=auth(free)).status_code == 200
    monkeypatch.setattr(rosters, "solve_roster", lambda *a, **k: pytest.fail("solved approved week"))
    assert post(client, free, "again").status_code == 409
    assert post(client, free, "first").json()["approved"] is True
    assert state(client, free)["used"] == 1


def test_solver_and_save_failures_leave_the_full_allowance(client, free, monkeypatch):
    original = ScopedCollection.insert

    async def fail_save(self, document):
        if self._collection is db.rosters:
            raise RuntimeError("write failed")
        return await original(self, document)

    def fail_solver(*args, **kwargs):
        raise RuntimeError("solve failed")

    for target, name, failure in ((rosters, "solve_roster", fail_solver),
                                  (ScopedCollection, "insert", fail_save)):
        with monkeypatch.context() as patch:
            patch.setattr(target, name, failure)
            with pytest.raises(RuntimeError, match="failed"):
                post(client, free, "retry")
        assert state(client, free)["remaining"] == 2
        assert asyncio.run(db.generation_usage.count_documents({})) == 0
    assert post(client, free, "retry").status_code == 200


def test_while_solver_is_busy_the_last_place_is_reserved_but_not_spent(client, free, monkeypatch):
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 1)
    started, finish = asyncio.Event(), asyncio.Event()
    calls = []

    async def summary(*args):
        calls.append(1)
        if len(calls) == 1:
            started.set()
            await asyncio.wait_for(finish.wait(), timeout=6)
        return "test"

    async def wait_started():
        await asyncio.wait_for(started.wait(), timeout=6)

    monkeypatch.setattr(rosters.llm, "enabled", True)
    monkeypatch.setattr(rosters.llm, "summarise_roster", summary)
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(post, client, free, "first")
        client.portal.call(wait_started)
        try:
            assert state(client, free)["used"] == 0
            for key in ("first", "different"):
                response = post(client, free, key)
                assert response.status_code == 409
                assert response.json()["detail"]["retryable"]
        finally:
            client.portal.call(finish.set)
        saved = first.result().json()
    assert len(calls) == 1
    assert post(client, free, "first").json()["roster_id"] == saved["roster_id"]
    assert state(client, free)["used"] == 1


@pytest.mark.parametrize("duplicate", [True, False])
def test_two_workers_compete_for_the_last_free_generation(client, free, monkeypatch, duplicate):
    # Force both requests through the early check before either writes.
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 1)
    reserve = meter.reserve
    solve = rosters.solve_roster
    calls = []

    def counted_solver(*args, **kwargs):
        calls.append("solve")
        return solve(*args, **kwargs)

    async def summary(*args):
        calls.append("summary")
        return "test"

    monkeypatch.setattr(rosters, "solve_roster", counted_solver)
    monkeypatch.setattr(rosters.llm, "enabled", True)
    monkeypatch.setattr(rosters.llm, "summarise_roster", summary)
    gate = asyncio.Event()
    entered = 0

    async def simultaneous(*args):
        nonlocal entered
        entered += 1
        if entered == 2:
            gate.set()
        await asyncio.wait_for(gate.wait(), timeout=6)
        return await reserve(*args)

    monkeypatch.setattr(meter, "reserve", simultaneous)
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda key: post(client, free, key), ["one", "one" if duplicate else "two"]))
    assert sorted(r.status_code for r in results) == ([200, 200] if duplicate else [200, 402])
    assert calls == ["solve", "summary"]
    if duplicate:
        assert results[0].json()["roster_id"] == results[1].json()["roster_id"]
    assert asyncio.run(db.rosters.count_documents({})) == 1
    assert state(client, free)["used"] == 1


def test_approval_during_summary_releases_the_reservation(client, free, monkeypatch):
    async def approve(*args):
        async def closed(*args):
            return {"approved": True}
        patch.setattr(rosters, "_approved_for_week", closed)

    with monkeypatch.context() as patch:
        patch.setattr(rosters.llm, "enabled", True)
        patch.setattr(rosters.llm, "summarise_roster", approve)
        assert post(client, free, "closed").status_code == 409
    assert asyncio.run(db.generation_usage.count_documents({})) == 0
    assert state(client, free)["used"] == 0


def test_two_unlimited_requests_cannot_save_the_same_operation_twice(client, free, monkeypatch):
    monkeypatch.setattr(config, "BILLING_ENFORCED", False)
    original = meter.replay
    # Simulate the second worker having already checked the key before the first insert.
    saved = post(client, free, "duplicate").json()
    checked = False

    async def raced(*args):
        nonlocal checked
        if not checked:
            checked = True
            return None
        return await original(*args)

    monkeypatch.setattr(meter, "replay", raced)
    assert post(client, free, "duplicate").json()["roster_id"] == saved["roster_id"]
    assert asyncio.run(db.rosters.count_documents({})) == 1


def test_recovery_confirms_only_saved_drafts_and_releases_abandoned_places(client, free):
    first = post(client, free, "saved").json()
    shop = client.get("/api/shop", headers=auth(free)).json()["shop_id"]
    asyncio.run(db.generation_usage.update_one({"roster_id": first["roster_id"]},
                                               {"$set": {"pending": True, "reserved_at": 0}}))
    asyncio.run(db.generation_usage.insert_one({"shop_id": shop, "operation": "aborted",
                "slot": 1, "pending": True, "reserved_at": 0, "roster_id": "never-written"}))
    assert state(client, free)["used"] == 1
    assert post(client, free, "next").status_code == 200
    assert state(client, free)["remaining"] == 0


def test_expired_worker_cannot_publish_after_another_request_takes_its_place(client, free, monkeypatch):
    original = ScopedCollection.insert
    monkeypatch.setattr(config, "FREE_PLAN_ROSTER_LIMIT", 1)

    async def delayed(self, document):
        if self._collection is db.rosters:
            # Simulate another worker reclaiming the abandoned slot while this one slept.
            await db.generation_usage.delete_one({"roster_id": document["roster_id"]})
        return await original(self, document)

    with monkeypatch.context() as patch:
        patch.setattr(ScopedCollection, "insert", delayed)
        assert post(client, free, "stalled").status_code == 409
    assert client.get("/api/rosters", headers=auth(free)).json() == []
    assert post(client, free, "another").status_code == 200
    assert state(client, free)["used"] == 1


def test_a_crash_after_insert_recovers_the_draft_once(client, free, monkeypatch):
    async def interrupt(*args):
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(meter, "_publish", interrupt)
        with pytest.raises(RuntimeError, match="interrupted"):
            post(client, free, "retry")
    assert client.get("/api/rosters", headers=auth(free)).json() == []
    assert state(client, free)["remaining"] == 1
    replayed = post(client, free, "retry").json()
    drafts = client.get("/api/rosters", headers=auth(free)).json()
    assert [r["roster_id"] for r in drafts] == [replayed["roster_id"]]
    assert state(client, free)["used"] == 1


def test_two_first_shop_lookups_converge_on_one_allowance(client, monkeypatch):
    from app.services.shop_service import ensure_shop

    original = db.shops.find_one
    calls = 0

    async def both_saw_empty(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls <= 2:
            return None
        return await original(*args, **kwargs)

    monkeypatch.setattr(db.shops, "find_one", both_saw_empty)
    user = {"user_id": "first-owner"}
    assert asyncio.run(ensure_shop(user))["shop_id"] == asyncio.run(ensure_shop(user))["shop_id"]
    assert asyncio.run(db.shops.count_documents({"owner_id": user["user_id"]})) == 1


def test_pro_expiry_and_disabled_billing_resume_previous_balance(client, free, monkeypatch):
    assert post(client, free, "free").status_code == 200
    uid = client.get("/api/auth/me", headers=auth(free)).json()["user_id"]
    asyncio.run(db.payment_transactions.insert_one({
        "user_id": uid, "lookup_key": "roster_pro_yearly", "payment_status": "paid",
        "session_id": "checkout", "checkout_verified": True, "stripe_subscription_id": "sub",
        "paid_until": time.time() + 3600, "subscription_status": "active"}))
    assert state(client, free)["remaining"] is None
    assert post(client, free, "paid").status_code == 200
    asyncio.run(db.payment_transactions.update_one({"user_id": uid}, {"$set": {"paid_until": 0}}))
    assert state(client, free)["remaining"] == 1
    monkeypatch.setattr(config, "BILLING_ENFORCED", False)
    assert post(client, free, "disabled").status_code == 200
    assert state(client, free)["remaining"] is None
    monkeypatch.setattr(config, "BILLING_ENFORCED", True)
    assert post(client, free, "disabled").status_code == 200
    assert state(client, free)["remaining"] == 1


def test_migration_requires_evidence_excludes_imports_and_is_repeatable(client, free):
    shop = client.get("/api/shop", headers=auth(free)).json()["shop_id"]
    base = {"shop_id": shop, "generated_shifts": [], "seed": 0}
    asyncio.run(db.rosters.insert_many([
        {**base, "roster_id": "confirmed", "archived": True},
        {**base, "roster_id": "uncertain"},
        {**base, "roster_id": "import", "historical": True},
        {**base, "roster_id": "hist_legacy"},
        {**base, "roster_id": "rebalance", "seed": None},
        {"shop_id": shop, "roster_id": "unknown"}]))
    evidence = {shop: ["confirmed"]}
    plan = asyncio.run(migrate(evidence))["before_changes"][0]
    assert plan == {"shop_id": shop, "imported": 2, "rebalances": 1, "unverified_plan": 1,
                    "ambiguous": 1, "tracked": 0, "used": 0, "to_add": 1,
                    "remaining_if_free": 1, "unmatched_evidence": 0}
    assert asyncio.run(db.generation_usage.count_documents({})) == 0
    with pytest.raises(ValueError):
        asyncio.run(migrate({shop: ["import", "deleted"]}, commit=True))
    asyncio.run(migrate(evidence, commit=True))
    repeated = asyncio.run(migrate(evidence, commit=True))["before_changes"][0]
    assert repeated["to_add"] == 0
    assert state(client, free)["used"] == 1
