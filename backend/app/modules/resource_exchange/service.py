from fastapi import HTTPException

from ... import database


def list_resources(category: str | None = None):
    with database.connection() as db:
        if category:
            rows = db.execute(
                "SELECT * FROM resources WHERE category = ? ORDER BY created_at DESC, id DESC",
                (category,)
            ).fetchall()
        else:
            rows = db.execute("SELECT * FROM resources ORDER BY created_at DESC, id DESC").fetchall()
    return [dict(row) for row in rows]


def create_resource(owner_name: str, title: str, category: str, condition: str, description: str, location: str):
    with database.connection() as db:
        db.execute(
            """INSERT INTO resources
            (owner_name, title, category, condition, description, location, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (owner_name, title, category, condition, description, location, database.now_iso())
        )
        resource_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        return dict(db.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone())


def create_request(resource_id: int, requester_name: str, note: str):
    with database.connection() as db:
        resource = db.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
        if not resource:
            raise HTTPException(status_code=404, detail="Item not found.")
        if resource["status"] != "available":
            raise HTTPException(status_code=409, detail="This item is no longer available.")
        if resource["owner_name"].casefold() == requester_name.casefold():
            raise HTTPException(status_code=400, detail="You cannot request an item you listed.")
        db.execute(
            """INSERT INTO resource_requests
            (resource_id, requester_name, note, status, created_at)
            VALUES (?, ?, ?, 'pending', ?)""",
            (resource_id, requester_name, note, database.now_iso())
        )
        request_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.execute("UPDATE resources SET status = 'requested' WHERE id = ?", (resource_id,))
        return dict(db.execute("SELECT * FROM resource_requests WHERE id = ?", (request_id,)).fetchone())


def list_requests(display_name: str):
    with database.connection() as db:
        rows = db.execute(
            """
            SELECT rr.*, r.title AS resource_title, r.owner_name,
                CASE WHEN rr.requester_name = ? COLLATE NOCASE THEN 'requester' ELSE 'owner' END AS viewer_role
            FROM resource_requests rr
            JOIN resources r ON r.id = rr.resource_id
            WHERE rr.requester_name = ? COLLATE NOCASE OR r.owner_name = ? COLLATE NOCASE
            ORDER BY rr.created_at DESC, rr.id DESC
            """,
            (display_name, display_name, display_name)
        ).fetchall()
    return [dict(row) for row in rows]


def update_request_status(request_id: int, actor_name: str, status: str):
    with database.connection() as db:
        request = db.execute(
            """SELECT rr.*, r.owner_name FROM resource_requests rr
            JOIN resources r ON r.id = rr.resource_id WHERE rr.id = ?""",
            (request_id,)
        ).fetchone()
        if not request:
            raise HTTPException(status_code=404, detail="Request not found.")
        actor_role = None
        if request["status"] == "pending" and request["owner_name"].casefold() == actor_name.casefold() and status == "accepted":
            actor_role = "owner"
        elif request["status"] == "accepted" and request["requester_name"].casefold() == actor_name.casefold() and status == "completed":
            actor_role = "requester"
        if not actor_role:
            raise HTTPException(status_code=409, detail="This request cannot be updated by this member in its current state.")

        db.execute("UPDATE resource_requests SET status = ? WHERE id = ?", (status, request_id))
        if status == "completed":
            db.execute("UPDATE resources SET status = 'exchanged' WHERE id = ?", (request["resource_id"],))
        updated = db.execute(
            """SELECT rr.*, r.title AS resource_title, r.owner_name
            FROM resource_requests rr JOIN resources r ON r.id = rr.resource_id
            WHERE rr.id = ?""",
            (request_id,)
        ).fetchone()
        result = dict(updated)
        result["viewer_role"] = actor_role
        return result
