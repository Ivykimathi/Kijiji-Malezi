from datetime import datetime, timezone
import re
from uuid import uuid4

from fastapi import HTTPException

from ... import database
from ..accounts import service as accounts


def _present_circle(row, now: str) -> dict:
    item = dict(row)
    until = item.get("featured_until")
    item["is_featured"] = bool(until and until > now)
    item["joined"] = bool(item.get("joined"))
    return item


def list_circles(viewer_name: str | None = None):
    viewer = viewer_name or ""
    now = database.now_iso()
    with database.connection() as db:
        rows = db.execute(
            """
            SELECT c.*,
                (SELECT COUNT(*) FROM circle_members m WHERE m.circle_id = c.id) AS member_count,
                (SELECT COUNT(*) FROM posts p WHERE p.circle_id = c.id AND p.status = 'visible') AS post_count,
                CASE WHEN ? = '' THEN 0 ELSE EXISTS (
                    SELECT 1 FROM circle_members m
                    WHERE m.circle_id = c.id AND m.display_name = ? COLLATE NOCASE
                ) END AS joined
            FROM circles c
            WHERE c.visibility = 'public' OR EXISTS (
                SELECT 1 FROM circle_members m
                WHERE m.circle_id = c.id AND m.display_name = ? COLLATE NOCASE
            )
            ORDER BY CASE WHEN c.featured_until IS NOT NULL AND c.featured_until > ? THEN 0 ELSE 1 END, c.name
            """,
            (viewer, viewer, viewer, now)
        ).fetchall()
    return [_present_circle(row, now) for row in rows]


def create_circle(
    creator_name: str,
    name: str,
    stage: str,
    description: str,
    welcome_message: str,
    visibility: str = "public",
    user_id: int | None = None
):
    if visibility not in {"public", "private"}:
        raise HTTPException(status_code=400, detail="Choose a public or private circle.")
    if visibility == "private":
        accounts.assert_private_circle(user_id)
    slug = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-") or "circle"
    circle_id = f"{slug[:40]}-{uuid4().hex[:8]}"
    short_name = "".join(word[0] for word in name.split()[:3]).upper() or "C"
    with database.connection() as db:
        accounts.assert_circle_capacity(db, user_id, creator_name)
        db.execute(
            """INSERT INTO circles
            (id, name, short_name, stage, description, welcome_message, visibility)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (circle_id, name, short_name, stage, description, welcome_message, visibility)
        )
        db.execute(
            "INSERT INTO circle_members (circle_id, display_name, joined_at, user_id) VALUES (?, ?, ?, ?)",
            (circle_id, creator_name, database.now_iso(), user_id)
        )
        accounts.notice_circle_opened(db, user_id, creator_name, circle_id, name, visibility)
        row = db.execute(
            """SELECT c.*,
                (SELECT COUNT(*) FROM circle_members m WHERE m.circle_id = c.id) AS member_count,
                (SELECT COUNT(*) FROM posts p WHERE p.circle_id = c.id AND p.status = 'visible') AS post_count
            FROM circles c WHERE c.id = ?""",
            (circle_id,)
        ).fetchone()
    return dict(row)


def join_circle(circle_id: str, display_name: str, user_id: int | None = None):
    with database.connection() as db:
        circle = db.execute("SELECT id, visibility FROM circles WHERE id = ?", (circle_id,)).fetchone()
        visibility = circle["visibility"] if circle else None
    if visibility is None:
        raise HTTPException(status_code=404, detail="Circle not found.")
    if visibility == "private":
        accounts.assert_private_circle(user_id)
    with database.connection() as db:
        already = db.execute(
            "SELECT 1 FROM circle_members WHERE circle_id = ? AND display_name = ? COLLATE NOCASE",
            (circle_id, display_name)
        ).fetchone()
        if not already:
            accounts.assert_circle_capacity(db, user_id, display_name)
        db.execute(
            "INSERT OR IGNORE INTO circle_members (circle_id, display_name, joined_at, user_id) VALUES (?, ?, ?, ?)",
            (circle_id, display_name, database.now_iso(), user_id)
        )
        row = db.execute(
            "SELECT circle_id, display_name, joined_at FROM circle_members WHERE circle_id = ? AND display_name = ?",
            (circle_id, display_name)
        ).fetchone()
    return dict(row)


def list_posts(circle_id: str):
    with database.connection() as db:
        if not db.execute("SELECT 1 FROM circles WHERE id = ?", (circle_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Circle not found.")
        posts = db.execute(
            "SELECT * FROM posts WHERE circle_id = ? AND status = 'visible' ORDER BY created_at DESC, id DESC",
            (circle_id,)
        ).fetchall()
        result = []
        for post in posts:
            item = dict(post)
            item["comments"] = [
                dict(comment) for comment in db.execute(
                    "SELECT * FROM comments WHERE post_id = ? AND status = 'visible' ORDER BY created_at, id",
                    (post["id"],)
                ).fetchall()
            ]
            result.append(item)
    return result


def create_post(
    circle_id: str,
    author_name: str,
    title: str,
    body: str,
    post_type: str = "story",
    user_id: int | None = None
):
    with database.connection() as db:
        if not db.execute("SELECT 1 FROM circles WHERE id = ?", (circle_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Circle not found.")
        accounts.assert_post_capacity(db, user_id, author_name)
        db.execute(
            """INSERT INTO posts
            (circle_id, author_name, post_type, title, body, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (circle_id, author_name, post_type, title, body, database.now_iso())
        )
        post_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        return dict(db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone())


def add_comment(post_id: int, author_name: str, body: str):
    with database.connection() as db:
        post = db.execute("SELECT status FROM posts WHERE id = ?", (post_id,)).fetchone()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found.")
        if post["status"] != "visible":
            raise HTTPException(status_code=409, detail="This post is not available for discussion.")
        db.execute(
            "INSERT INTO comments (post_id, author_name, body, created_at) VALUES (?, ?, ?, ?)",
            (post_id, author_name, body, database.now_iso())
        )
        comment_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        return dict(db.execute("SELECT * FROM comments WHERE id = ?", (comment_id,)).fetchone())


def list_events(circle_id: str, display_name: str | None = None):
    with database.connection() as db:
        if not db.execute("SELECT 1 FROM circles WHERE id = ?", (circle_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Circle not found.")
        rows = db.execute(
            """
            SELECT e.*,
                (SELECT COUNT(*) FROM event_rsvps r WHERE r.event_id = e.id) AS rsvp_count,
                CASE WHEN ? = '' THEN 0 ELSE EXISTS (
                    SELECT 1 FROM event_rsvps r
                    WHERE r.event_id = e.id AND r.display_name = ? COLLATE NOCASE
                ) END AS is_attending
            FROM community_events e
            WHERE e.circle_id = ? AND e.starts_at > ?
            ORDER BY e.starts_at, e.id
            """,
            (display_name or "", display_name or "", circle_id, database.now_iso())
        ).fetchall()
    return [dict(row) for row in rows]


def create_event(
    circle_id: str,
    host_name: str,
    title: str,
    description: str,
    starts_at: datetime,
    event_format: str,
    location: str
):
    if starts_at.tzinfo is None or starts_at.utcoffset() is None:
        raise HTTPException(status_code=400, detail="Event time must include a timezone.")
    starts_at = starts_at.astimezone(timezone.utc)
    if starts_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Choose a future date and time.")
    with database.connection() as db:
        if not db.execute("SELECT 1 FROM circles WHERE id = ?", (circle_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Circle not found.")
        db.execute(
            """INSERT INTO community_events
            (circle_id, host_name, title, description, starts_at, event_format, location, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                circle_id,
                host_name,
                title,
                description,
                starts_at.isoformat(timespec="seconds"),
                event_format,
                location,
                database.now_iso()
            )
        )
        event_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        accounts.notice_gathering(db, circle_id, host_name, title, event_id)
        row = db.execute(
            """SELECT e.*,
                (SELECT COUNT(*) FROM event_rsvps r WHERE r.event_id = e.id) AS rsvp_count,
                0 AS is_attending
            FROM community_events e WHERE e.id = ?""",
            (event_id,)
        ).fetchone()
    return dict(row)


def rsvp_to_event(event_id: int, display_name: str):
    with database.connection() as db:
        event = db.execute(
            "SELECT id, starts_at FROM community_events WHERE id = ?",
            (event_id,)
        ).fetchone()
        if not event:
            raise HTTPException(status_code=404, detail="Event not found.")
        if event["starts_at"] <= database.now_iso():
            raise HTTPException(status_code=409, detail="This event has already started.")
        cursor = db.execute(
            "INSERT OR IGNORE INTO event_rsvps (event_id, display_name, created_at) VALUES (?, ?, ?)",
            (event_id, display_name, database.now_iso())
        )
        if cursor.rowcount:
            accounts.notice_rsvp(db, event_id, display_name)
        count = db.execute(
            "SELECT COUNT(*) FROM event_rsvps WHERE event_id = ?",
            (event_id,)
        ).fetchone()[0]
    return {"event_id": event_id, "display_name": display_name, "rsvp_count": count, "is_attending": True}


def report_content(target_type: str, target_id: int, reporter_name: str, reason: str, details: str):
    target_tables = {"post": "posts", "comment": "comments"}
    table = target_tables.get(target_type)
    if not table:
        raise HTTPException(status_code=400, detail="Unsupported content type.")
    with database.connection() as db:
        target = db.execute(f"SELECT status FROM {table} WHERE id = ?", (target_id,)).fetchone()
        if not target:
            raise HTTPException(status_code=404, detail="Content not found.")
        if target["status"] != "visible":
            raise HTTPException(status_code=409, detail="This content is already unavailable.")
        cursor = db.execute(
            """INSERT INTO content_reports
            (target_type, target_id, reporter_name, reason, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(reporter_name, target_type, target_id) DO NOTHING""",
            (target_type, target_id, reporter_name, reason, details, database.now_iso())
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=409, detail="You have already reported this content.")
        report_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM content_reports WHERE id = ?", (report_id,)).fetchone()
    return dict(row)


def list_moderation_reports():
    with database.connection() as db:
        rows = db.execute(
            """
            SELECT r.*,
                CASE WHEN r.target_type = 'post' THEN p.title
                     ELSE 'Comment on: ' || parent.title END AS content_title,
                CASE WHEN r.target_type = 'post' THEN p.body ELSE comment.body END AS content_body,
                CASE WHEN r.target_type = 'post' THEN p.author_name ELSE comment.author_name END AS content_author,
                COALESCE(post_circle.name, comment_circle.name) AS circle_name
            FROM content_reports r
            LEFT JOIN posts p ON r.target_type = 'post' AND p.id = r.target_id
            LEFT JOIN circles post_circle ON post_circle.id = p.circle_id
            LEFT JOIN comments comment ON r.target_type = 'comment' AND comment.id = r.target_id
            LEFT JOIN posts parent ON parent.id = comment.post_id
            LEFT JOIN circles comment_circle ON comment_circle.id = parent.circle_id
            WHERE r.status = 'open'
            ORDER BY r.created_at, r.id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def resolve_report(report_id: int, moderator_name: str, action: str):
    with database.connection() as db:
        report = db.execute(
            "SELECT * FROM content_reports WHERE id = ?",
            (report_id,)
        ).fetchone()
        if not report:
            raise HTTPException(status_code=404, detail="Report not found.")
        if report["status"] != "open":
            raise HTTPException(status_code=409, detail="This report has already been resolved.")
        if action == "hide":
            table = "posts" if report["target_type"] == "post" else "comments"
            db.execute(f"UPDATE {table} SET status = 'hidden' WHERE id = ?", (report["target_id"],))
            status = "reviewed"
        elif action == "dismiss":
            status = "dismissed"
        else:
            raise HTTPException(status_code=400, detail="Unsupported moderation action.")
        db.execute(
            """UPDATE content_reports
            SET status = ?, resolution_action = ?, moderator_name = ?, resolved_at = ?
            WHERE id = ?""",
            (status, action, moderator_name, database.now_iso(), report_id)
        )
        row = db.execute("SELECT * FROM content_reports WHERE id = ?", (report_id,)).fetchone()
    return dict(row)
