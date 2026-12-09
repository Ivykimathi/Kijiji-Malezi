from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from ... import database
from ..accounts import service as accounts

FIRST_LOOK = timedelta(hours=12)


def preview_remaining(created_at: str) -> tuple[int, int]:
    created = datetime.fromisoformat(created_at)
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    seconds = int(((created + FIRST_LOOK) - datetime.now(timezone.utc)).total_seconds())
    if seconds <= 0:
        return 0, 0
    minutes = (seconds + 59) // 60
    return minutes // 60, minutes % 60


def expire_stale_requests(db):
    cutoff = (datetime.now(timezone.utc) - timedelta(days=14)).isoformat(timespec="seconds")
    stale = db.execute(
        "SELECT id, resource_id FROM resource_requests WHERE status = 'pending' AND created_at < ?",
        (cutoff,)
    ).fetchall()
    for row in stale:
        db.execute("UPDATE resource_requests SET status = 'expired' WHERE id = ?", (row["id"],))
        _release_resource_if_idle(db, row["resource_id"])


def _release_resource_if_idle(db, resource_id: int):
    active = db.execute(
        """SELECT COUNT(*) AS total FROM resource_requests
        WHERE resource_id = ? AND status IN ('pending', 'accepted', 'collecting')""",
        (resource_id,)
    ).fetchone()["total"]
    if active:
        return
    current = db.execute("SELECT status FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if current and current["status"] != "exchanged":
        db.execute("UPDATE resources SET status = 'available' WHERE id = ?", (resource_id,))


def list_resources(category: str | None = None, access: str = "open", viewer_name: str | None = None):
    cutoff = (datetime.now(timezone.utc) - FIRST_LOOK).isoformat(timespec="seconds")
    with database.connection() as db:
        expire_stale_requests(db)
        if category:
            rows = db.execute(
                "SELECT * FROM resources WHERE category = ? ORDER BY created_at DESC, id DESC",
                (category,)
            ).fetchall()
        else:
            rows = db.execute("SELECT * FROM resources ORDER BY created_at DESC, id DESC").fetchall()
        saved_ids = set()
        if viewer_name:
            saved_ids = {
                row["resource_id"] for row in db.execute(
                    """SELECT s.resource_id FROM saved_resources s
                    JOIN users u ON u.id = s.user_id
                    WHERE u.name = ? COLLATE NOCASE""",
                    (viewer_name,)
                ).fetchall()
            }
    items = []
    for row in rows:
        item = dict(row)
        fresh = item["created_at"] > cutoff and item["owner_name"].casefold() != (viewer_name or "").casefold()
        item["preview_only"] = bool(access == "village" and fresh)
        item["saved"] = item["id"] in saved_ids
        if item["preview_only"]:
            item["description"] = ""
            item["location"] = ""
            hours, minutes = preview_remaining(item["created_at"])
        else:
            hours, minutes = 0, 0
        item["preview_hours"] = hours
        item["preview_minutes"] = minutes
        items.append(item)
    return items


def create_resource(
    owner_name: str,
    title: str,
    category: str,
    condition: str,
    description: str,
    location: str,
    offer_type: str = "donate",
    price_kes: int = 0
):
    if offer_type not in {"donate", "sell"}:
        raise HTTPException(status_code=400, detail="Choose donate or sell.")
    if offer_type == "donate":
        price_kes = 0
    elif not isinstance(price_kes, int) or price_kes < 1 or price_kes > 5000:
        raise HTTPException(status_code=400, detail="Name a throwaway price, from KES 1 to 5,000.")
    with database.connection() as db:
        db.execute(
            """INSERT INTO resources
            (owner_name, title, category, condition, description, location, offer_type, price_kes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (owner_name, title, category, condition, description, location, offer_type, price_kes, database.now_iso())
        )
        resource_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        accounts.notice_item_offered(db, owner_name, title, resource_id)
        return dict(db.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone())


def create_request(resource_id: int, requester_name: str, note: str, user_id: int | None = None):
    with database.connection() as db:
        expire_stale_requests(db)
        resource = db.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
        if not resource:
            raise HTTPException(status_code=404, detail="Item not found.")
        if resource["status"] != "available":
            raise HTTPException(status_code=409, detail="This item is no longer available.")
        if resource["owner_name"].casefold() == requester_name.casefold():
            raise HTTPException(status_code=400, detail="You cannot request an item you listed.")
        if _is_in_first_look(resource, requester_name) and user_id and accounts.plan_for(user_id) != "plus":
            raise HTTPException(
                status_code=402,
                detail="This item is in first look for Mama Plus. It opens to the whole village in a few hours."
            )
        accounts.assert_request_capacity(db, user_id, requester_name)
        db.execute(
            """INSERT INTO resource_requests
            (resource_id, requester_name, user_id, note, status, created_at)
            VALUES (?, ?, ?, ?, 'pending', ?)""",
            (resource_id, requester_name, user_id, note, database.now_iso())
        )
        request_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.execute("UPDATE resources SET status = 'requested' WHERE id = ?", (resource_id,))
        accounts.notice_request_received(
            db, resource["owner_name"], user_id, requester_name, resource["title"], request_id
        )
        return dict(db.execute("SELECT * FROM resource_requests WHERE id = ?", (request_id,)).fetchone())


def list_requests(display_name: str):
    with database.connection() as db:
        expire_stale_requests(db)
        rows = db.execute(
            """
            SELECT rr.*, r.title AS resource_title, r.owner_name, r.offer_type, r.price_kes,
                CASE WHEN rr.requester_name = ? COLLATE NOCASE THEN 'requester' ELSE 'owner' END AS viewer_role
            FROM resource_requests rr
            JOIN resources r ON r.id = rr.resource_id
            WHERE rr.requester_name = ? COLLATE NOCASE OR r.owner_name = ? COLLATE NOCASE
            ORDER BY rr.created_at DESC, rr.id DESC
            """,
            (display_name, display_name, display_name)
        ).fetchall()
    return [dict(row) for row in rows]


def update_request_status(
    request_id: int,
    actor_name: str,
    status: str,
    handover_note: str = "",
    delivery: str = "meet"
):
    with database.connection() as db:
        expire_stale_requests(db)
        request = db.execute(
            """SELECT rr.*, r.owner_name, r.title AS resource_title, r.status AS resource_status
            FROM resource_requests rr
            JOIN resources r ON r.id = rr.resource_id WHERE rr.id = ?""",
            (request_id,)
        ).fetchone()
        if not request:
            raise HTTPException(status_code=404, detail="Request not found.")
        owner = request["owner_name"].casefold() == actor_name.casefold()
        requester = request["requester_name"].casefold() == actor_name.casefold()
        current = request["status"]
        actor_role = None
        resource_status = None
        if current == "pending" and owner and status == "accepted":
            actor_role = "owner"
            resource_status = "accepted"
        elif current == "pending" and owner and status == "rejected":
            actor_role = "owner"
            resource_status = "release"
        elif current == "pending" and requester and status == "cancelled":
            actor_role = "requester"
            resource_status = "release"
        elif current == "accepted" and (owner or requester) and status == "collecting":
            actor_role = "owner" if owner else "requester"
            resource_status = "collecting"
        elif current in {"accepted", "collecting"} and requester and status == "completed":
            actor_role = "requester"
            resource_status = "exchanged"
        elif current in {"accepted", "collecting"} and owner and status == "cancelled":
            actor_role = "owner"
            resource_status = "release"
        if not actor_role:
            raise HTTPException(status_code=409, detail="This request cannot be updated by this member in its current state.")

        note = handover_note.strip()
        method = delivery if delivery in {"meet", "bolt_send"} else "meet"
        if status == "collecting":
            if len(note) < 4:
                if method == "bolt_send":
                    raise HTTPException(
                        status_code=400,
                        detail="Name a public pickup point and the day. The recipient pays Bolt Send."
                    )
                raise HTTPException(status_code=400, detail="Say where and when you will meet, in a public place.")
            db.execute(
                """UPDATE resource_requests
                SET status = ?, handover_note = ?, delivery_method = ? WHERE id = ?""",
                (status, note, method, request_id)
            )
        elif note:
            db.execute(
                "UPDATE resource_requests SET status = ?, handover_note = ? WHERE id = ?",
                (status, note, request_id)
            )
        else:
            db.execute("UPDATE resource_requests SET status = ? WHERE id = ?", (status, request_id))
        actor_id = accounts._user_id_for_name(db, actor_name)
        if status == "accepted":
            others = db.execute(
                """SELECT id, user_id, requester_name FROM resource_requests
                WHERE resource_id = ? AND id != ? AND status = 'pending'""",
                (request["resource_id"], request_id)
            ).fetchall()
            db.execute(
                """UPDATE resource_requests SET status = 'rejected'
                WHERE resource_id = ? AND id != ? AND status = 'pending'""",
                (request["resource_id"], request_id)
            )
            accounts.notice_request_accepted(
                db,
                request["user_id"],
                actor_id,
                request["owner_name"],
                request["resource_title"],
                request_id,
                request["requester_name"]
            )
            for other in others:
                accounts.notice_request_declined(
                    db,
                    other["user_id"],
                    other["requester_name"],
                    actor_id,
                    request["owner_name"],
                    request["resource_title"],
                    other["id"]
                )
        elif status == "rejected" and owner:
            accounts.notice_request_declined(
                db,
                request["user_id"],
                request["requester_name"],
                actor_id,
                request["owner_name"],
                request["resource_title"],
                request_id
            )
        elif status == "cancelled" and requester and current == "pending":
            accounts.notice_request_withdrawn(
                db,
                request["owner_name"],
                request["user_id"],
                request["requester_name"],
                request["resource_title"],
                request_id
            )
        elif status == "cancelled" and owner:
            accounts.notice_request_declined(
                db,
                request["user_id"],
                request["requester_name"],
                actor_id,
                request["owner_name"],
                request["resource_title"],
                request_id
            )
        if resource_status == "release":
            _release_resource_if_idle(db, request["resource_id"])
        else:
            db.execute("UPDATE resources SET status = ? WHERE id = ?", (resource_status, request["resource_id"]))
        updated = db.execute(
            """SELECT rr.*, r.title AS resource_title, r.owner_name, r.offer_type, r.price_kes
            FROM resource_requests rr JOIN resources r ON r.id = rr.resource_id
            WHERE rr.id = ?""",
            (request_id,)
        ).fetchone()
        result = dict(updated)
        result["viewer_role"] = actor_role
        return result


def _is_in_first_look(resource, viewer_name: str) -> bool:
    cutoff = (datetime.now(timezone.utc) - FIRST_LOOK).isoformat(timespec="seconds")
    return resource["created_at"] > cutoff and resource["owner_name"].casefold() != viewer_name.casefold()


def save_resource(user, resource_id: int, saved: bool) -> dict:
    if accounts.effective_plan(user) != "plus":
        raise HTTPException(status_code=402, detail="Saving items for later is part of Mama Plus.")
    with database.connection() as db:
        resource = db.execute("SELECT id FROM resources WHERE id = ?", (resource_id,)).fetchone()
        if not resource:
            raise HTTPException(status_code=404, detail="Item not found.")
        if saved:
            db.execute(
                "INSERT OR IGNORE INTO saved_resources (user_id, resource_id, created_at) VALUES (?, ?, ?)",
                (user["id"], resource_id, database.now_iso())
            )
        else:
            db.execute(
                "DELETE FROM saved_resources WHERE user_id = ? AND resource_id = ?",
                (user["id"], resource_id)
            )
    return {"resource_id": resource_id, "saved": saved}


def list_saved(user) -> list:
    if accounts.effective_plan(user) != "plus":
        return []
    with database.connection() as db:
        rows = db.execute(
            """SELECT r.* FROM resources r
            JOIN saved_resources s ON s.resource_id = r.id
            WHERE s.user_id = ?
            ORDER BY s.created_at DESC""",
            (user["id"],)
        ).fetchall()
    return [dict(row) for row in rows]
