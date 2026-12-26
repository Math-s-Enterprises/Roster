"""Dry run by default. Never infer past plan status from today's subscription.

Optional JSON evidence maps shop IDs to roster IDs independently verified as
successful generations under enforced Free billing. Review before --commit.
"""
import argparse
import asyncio
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config, db
from app.services.generation_usage import generated, imported
from app.tenancy import ShopScope


async def inspect_shop(scope, verified):
    records = {row["roster_id"]: row async for row in scope.generation_usage.stream()
               if "roster_id" in row}
    used = sum("slot" in row and not row["pending"] for row in records.values())
    counts = dict(imported=0, rebalances=0, unverified_plan=0, ambiguous=0, tracked=0)
    proposed = []
    async for row in scope.rosters.stream():
        rid = row.get("roster_id")
        if imported(row):
            counts["imported"] += 1
        elif rid in records:
            counts["tracked"] += 1
        elif not rid or not generated(row) or "seed" not in row:
            counts["ambiguous"] += 1
        elif row["seed"] is None or (row.get("training_context") or {}).get("only_day"):
            counts["rebalances"] += 1
        elif type(row["seed"]) is not int:
            counts["ambiguous"] += 1
        elif rid not in verified:
            counts["unverified_plan"] += 1
        else:
            proposed.append(row)
    ids = [row["roster_id"] for row in proposed]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate roster IDs require review before migration.")
    return {**counts, "shop_id": scope.shop_id, "used": used, "to_add": len(ids),
            "unmatched_evidence": len(verified - set(ids) - set(records)),
            "remaining_if_free": max(0, config.FREE_PLAN_ROSTER_LIMIT - used - len(ids))}, proposed


async def migrate(evidence, *, commit=False):
    # Enumerate tenants once. All roster and usage access remains shop-scoped.
    shops = await db.shops.find({}, {"_id": 0, "shop_id": 1, "owner_id": 1}).to_list(None)
    owners = Counter(shop.get("owner_id") for shop in shops)
    duplicates = sum(n > 1 for n in owners.values())
    if set(evidence) - {s["shop_id"] for s in shops}:
        raise ValueError("Evidence contains an unknown shop.")
    plans = []
    for shop in shops:
        scope = ShopScope(shop, {})
        report, rows = await inspect_shop(scope, set(evidence.get(scope.shop_id, [])))
        plans.append((scope, report, rows))
    summary = {"database": config.DB_NAME, "limit": config.FREE_PLAN_ROSTER_LIMIT,
               "shops": len(shops), "duplicate_owners": duplicates,
               "before_changes": [report for _, report, _ in plans]}
    print(json.dumps({"mode": "apply" if commit else "dry run", **summary}, indent=2), flush=True)
    if commit:
        if duplicates or any(r["unmatched_evidence"] for _, r, _ in plans):
            raise ValueError("Resolve duplicate owners or unmatched evidence first.")
        for scope, report, rows in plans:
            for index, row in enumerate(rows, start=report["used"]):
                rid = row["roster_id"]
                await scope.generation_usage.insert({
                    "operation": "legacy:" + rid, "roster_id": rid, "slot": index,
                    "pending": False, "created_at": row.get("created_at"),
                    "request": {"week_start": row.get("week_start"),
                                "department": row.get("department"),
                                "keep_pinned": False, "only_day": None},
                })
    return summary


async def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verified-free", type=Path, help="Reviewed JSON evidence, keyed by shop ID")
    parser.add_argument("--commit", action="store_true", help="Apply reviewed entries while generation is paused")
    args = parser.parse_args()
    try:
        evidence = json.loads(args.verified_free.read_text()) if args.verified_free else {}
        if not isinstance(evidence, dict) or not all(
            isinstance(ids, list) and all(isinstance(rid, str) for rid in ids)
            for ids in evidence.values()
        ):
            parser.error("Expected a mapping of shops to lists of roster IDs.")
        await migrate(evidence, commit=args.commit)
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(run())
