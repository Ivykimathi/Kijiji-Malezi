from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException

from ... import database
from ...security import hash_password, new_token, verify_password

KENYA = timezone(timedelta(hours=3))
FREE_CIRCLES = 2
FREE_POSTS = 8
FREE_REQUESTS = 1
PLUS_REQUESTS = 3
MONTH_DAYS = 31
YEAR_DAYS = 365
PRICES = {"month": 499, "year": 3990, "gift": 499, "feature": 1500, "expert": 2500}

PROMPTS = [
    "What do you wish someone had told you this week?",
    "Is there a small win you want another mama to hear?",
    "What are you tired of figuring out on your own?",
    "What has felt kinder than you expected?",
    "Which question have you been saving for someone who has been here?",
    "What would you pass on if a friend asked today?",
    "Where do you need a little more company?"
]


def effective_plan(user) -> str:
    if not user or user["plan"] != "plus":
        return "free"
    until = user["plan_until"]
    if until and until <= database.now_iso():
        return "free"
    return "plus"


def plan_for(user_id: int) -> str:
    with database.connection() as db:
        user = db.execute("SELECT plan, plan_until FROM users WHERE id = ?", (user_id,)).fetchone()
    return effective_plan(user) if user else "free"


def limits_for(plan: str) -> dict:
    if plan == "plus":
        return {"circles": None, "posts_per_30_days": None, "open_requests": PLUS_REQUESTS}
    return {"circles": FREE_CIRCLES, "posts_per_30_days": FREE_POSTS, "open_requests": FREE_REQUESTS}


def usage_for(user) -> dict:
    plan = effective_plan(user)
    name = user["name"]
    since = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(timespec="seconds")
    with database.connection() as db:
        circles = db.execute(
            "SELECT COUNT(*) FROM circle_members WHERE user_id = ? OR (user_id IS NULL AND display_name = ? COLLATE NOCASE)",
            (user["id"], name)
        ).fetchone()[0]
        posts = db.execute(
            "SELECT COUNT(*) FROM posts WHERE author_name = ? COLLATE NOCASE AND created_at >= ?",
            (name, since)
        ).fetchone()[0]
        requests = db.execute(
            """SELECT COUNT(*) FROM resource_requests
            WHERE requester_name = ? COLLATE NOCASE AND status IN ('pending', 'accepted')""",
            (name,)
        ).fetchone()[0]
    limits = limits_for(plan)
    return {"plan": plan, "circles": circles, "posts": posts, "open_requests": requests, "limits": limits}


def public_user(user, include_usage: bool = True) -> dict:
    plan = effective_plan(user)
    payload = {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "stage": user["stage"],
        "stage_note": user["stage_note"],
        "parent_role": user["parent_role"],
        "child_status": user["child_status"],
        "due_on": user["due_on"],
        "child_born_on": user["child_born_on"],
        "plan": plan,
        "plan_until": user["plan_until"],
        "is_moderator": bool(user["is_moderator"])
    }
    if include_usage:
        payload["usage"] = usage_for(user)
    return payload


def user_from_authorization(authorization: str | None):
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="Sign in to continue.")
    with database.connection() as db:
        user = db.execute(
            """SELECT u.* FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ? AND s.expires_at > ?""",
            (token.strip(), database.now_iso())
        ).fetchone()
        snapshot = dict(user) if user else None
    if not snapshot:
        raise HTTPException(status_code=401, detail="Your session has ended. Sign in again.")
    return snapshot


def _apply_pending_gifts(db, user_id: int, email: str):
    gifts = db.execute(
        "SELECT * FROM gifts WHERE recipient_email = ? AND applied_at IS NULL",
        (email,)
    ).fetchall()
    for gift in gifts:
        _extend_plan(db, user_id, gift["months"] * MONTH_DAYS)
        db.execute(
            "UPDATE gifts SET applied_at = ?, recipient_user_id = ? WHERE id = ?",
            (database.now_iso(), user_id, gift["id"])
        )


def register(
    name: str,
    email: str,
    password: str,
    stage: str,
    stage_note: str,
    plan: str = "free",
    parent_role: str = "mom",
    child_status: str | None = None,
    due_on: str = "",
    child_born_on: str = ""
) -> dict:
    chosen = plan if plan in ("free", "plus") else "free"
    if parent_role not in {"mom", "dad"}:
        raise HTTPException(status_code=400, detail="Join as a mother or a father.")
    child_status = child_status or _child_status_for(stage)
    due_on = _clean_day(due_on, "due date", future=True)
    child_born_on = _clean_day(child_born_on, "birth date", future=False)
    if child_status == "expecting":
        child_born_on = ""
    elif child_status == "born" and child_born_on == "" and due_on:
        due_on = ""
    stage = _stage_from_child(child_status, child_born_on, stage)
    with database.connection() as db:
        if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            raise HTTPException(status_code=409, detail="An account with this email is already in the village.")
        db.execute(
            """INSERT INTO users
            (name, email, password_hash, stage, stage_note, plan, parent_role, child_status, due_on, child_born_on, created_at)
            VALUES (?, ?, ?, ?, ?, 'free', ?, ?, ?, ?, ?)""",
            (
                name,
                email,
                hash_password(password),
                stage,
                stage_note,
                parent_role,
                child_status,
                due_on,
                child_born_on,
                database.now_iso()
            )
        )
        user_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        _apply_pending_gifts(db, user_id, email)
        if chosen == "plus":
            _extend_plan(db, user_id, MONTH_DAYS)
            _record_payment(db, user_id, "month", PRICES["month"], "Mama Plus for a month")
        token = _start_session(db, user_id)
        user = dict(db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())
    return {"token": token, "user": public_user(user)}


def login(email: str, password: str) -> dict:
    with database.connection() as db:
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not verify_password(password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="That email and password do not match.")
        token = _start_session(db, user["id"])
        snapshot = dict(user)
    return {"token": token, "user": public_user(snapshot)}


def logout(token: str):
    with database.connection() as db:
        db.execute("DELETE FROM sessions WHERE token = ?", (token,))


def _start_session(db, user_id: int) -> str:
    token = new_token()
    expires = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(timespec="seconds")
    db.execute(
        "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (token, user_id, database.now_iso(), expires)
    )
    return token


def update_profile(
    user,
    name: str | None,
    stage: str | None,
    stage_note: str | None,
    parent_role: str | None = None,
    child_status: str | None = None,
    due_on: str | None = None,
    child_born_on: str | None = None
) -> dict:
    next_name = name or user["name"]
    next_note = user["stage_note"] if stage_note is None else stage_note
    if user["is_moderator"]:
        next_role = user["parent_role"] or "staff"
        next_status = user["child_status"]
        next_due = user["due_on"]
        next_born = user["child_born_on"]
        next_stage = stage or user["stage"]
    else:
        next_role = parent_role or user["parent_role"] or "mom"
        if next_role not in {"mom", "dad"}:
            raise HTTPException(status_code=400, detail="Choose mother or father.")
        next_status = child_status or user["child_status"] or _child_status_for(stage or user["stage"])
        next_due = user["due_on"] if due_on is None else _clean_day(due_on, "due date", future=True)
        next_born = user["child_born_on"] if child_born_on is None else _clean_day(child_born_on, "birth date", future=False)
        if next_status == "expecting":
            next_born = ""
        elif next_status == "born" and not next_born:
            raise HTTPException(status_code=400, detail="Add the child's birth date.")
        next_stage = _stage_from_child(next_status, next_born, stage or user["stage"])
    with database.connection() as db:
        if next_name.casefold() != user["name"].casefold():
            taken = db.execute(
                """SELECT 1 FROM circle_members
                WHERE display_name = ? COLLATE NOCASE AND display_name != ? COLLATE NOCASE""",
                (next_name, user["name"])
            ).fetchone()
            if taken:
                raise HTTPException(
                    status_code=409,
                    detail="Another mama in a circle already uses that name. Try a name that is just yours."
                )
            _rename_member(db, user["name"], next_name)
        db.execute(
            """UPDATE users
            SET name = ?, stage = ?, stage_note = ?, parent_role = ?, child_status = ?, due_on = ?, child_born_on = ?
            WHERE id = ?""",
            (next_name, next_stage, next_note, next_role, next_status, next_due, next_born, user["id"])
        )
        updated = dict(db.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone())
    return public_user(updated)


def _rename_member(db, old_name: str, new_name: str):
    pairs = [
        ("circle_members", "display_name"),
        ("posts", "author_name"),
        ("comments", "author_name"),
        ("content_reports", "reporter_name"),
        ("content_reports", "moderator_name"),
        ("resources", "owner_name"),
        ("resource_requests", "requester_name"),
        ("community_events", "host_name"),
        ("event_rsvps", "display_name")
    ]
    for table, column in pairs:
        db.execute(
            f"UPDATE {table} SET {column} = ? WHERE {column} = ? COLLATE NOCASE",
            (new_name, old_name)
        )


def _extend_plan(db, user_id: int, days: int):
    row = db.execute("SELECT plan_until FROM users WHERE id = ?", (user_id,)).fetchone()
    start = datetime.now(timezone.utc)
    if row and row["plan_until"]:
        current = datetime.fromisoformat(row["plan_until"])
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        if current > start:
            start = current
    until = (start + timedelta(days=days)).isoformat(timespec="seconds")
    db.execute("UPDATE users SET plan = 'plus', plan_until = ? WHERE id = ?", (until, user_id))


def subscribe(user, interval: str) -> dict:
    days = YEAR_DAYS if interval == "year" else MONTH_DAYS
    amount = PRICES[interval]
    label = "Mama Plus for a year" if interval == "year" else "Mama Plus for a month"
    with database.connection() as db:
        _extend_plan(db, user["id"], days)
        _record_payment(db, user["id"], interval, amount, label)
        updated = dict(db.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone())
    return {"user": public_user(updated), "receipt": {"label": label, "amount_kes": amount}}


def gift_plus(user, recipient_email: str) -> dict:
    if recipient_email == user["email"]:
        raise HTTPException(status_code=400, detail="You can gift Mama Plus to another mama, not to yourself.")
    with database.connection() as db:
        db.execute(
            """INSERT INTO gifts
            (from_user_id, recipient_email, months, amount_kes, created_at)
            VALUES (?, ?, 1, ?, ?)""",
            (user["id"], recipient_email, PRICES["gift"], database.now_iso())
        )
        recipient = db.execute("SELECT id FROM users WHERE email = ?", (recipient_email,)).fetchone()
        if recipient:
            _apply_pending_gifts(db, recipient["id"], recipient_email)
            note = "She already has an account, so the month is waiting for her."
        else:
            note = "The month will be waiting when she joins with this email."
        _record_payment(db, user["id"], "gift", PRICES["gift"], f"A gifted month for {recipient_email}")
    return {"amount_kes": PRICES["gift"], "recipient_email": recipient_email, "note": note}


def feature_circle(user, circle_id: str) -> dict:
    with database.connection() as db:
        circle = db.execute("SELECT * FROM circles WHERE id = ?", (circle_id,)).fetchone()
        if not circle:
            raise HTTPException(status_code=404, detail="Circle not found.")
        member = db.execute(
            "SELECT 1 FROM circle_members WHERE circle_id = ? AND display_name = ? COLLATE NOCASE",
            (circle_id, user["name"])
        ).fetchone()
        if not member:
            raise HTTPException(status_code=403, detail="Join this circle before you host it at the front of the village.")
        if circle["visibility"] == "private":
            raise HTTPException(status_code=400, detail="A private circle stays quiet. Host a public circle instead.")
        start = datetime.now(timezone.utc)
        if circle["featured_until"]:
            current = datetime.fromisoformat(circle["featured_until"])
            if current.tzinfo is None:
                current = current.replace(tzinfo=timezone.utc)
            if current > start:
                start = current
        until = (start + timedelta(days=30)).isoformat(timespec="seconds")
        db.execute(
            "UPDATE circles SET is_featured = 1, featured_until = ? WHERE id = ?",
            (until, circle_id)
        )
        _record_payment(db, user["id"], "feature", PRICES["feature"], f"Hosted {circle['name']} for 30 days")
    return {"circle_id": circle_id, "featured_until": until, "amount_kes": PRICES["feature"]}


def list_receipts(user_id: int) -> list:
    with database.connection() as db:
        rows = db.execute(
            """SELECT id, kind, amount_kes, detail, created_at
            FROM payments WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 12""",
            (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def record_payment(db, user_id: int, kind: str, amount: int, detail: str):
    _record_payment(db, user_id, kind, amount, detail)


def _record_payment(db, user_id: int, kind: str, amount: int, detail: str):
    db.execute(
        "INSERT INTO payments (user_id, kind, amount_kes, detail, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, kind, amount, detail, database.now_iso())
    )


def list_journal(user) -> list:
    _require_plus(user, "The milestone journal is part of Mama Plus.")
    with database.connection() as db:
        rows = db.execute(
            "SELECT * FROM journal_entries WHERE user_id = ? ORDER BY moment_on DESC, id DESC",
            (user["id"],)
        ).fetchall()
    return [dict(row) for row in rows]


def add_journal(user, title: str, body: str, moment_on: str) -> dict:
    _require_plus(user, "The milestone journal is part of Mama Plus.")
    with database.connection() as db:
        db.execute(
            """INSERT INTO journal_entries (user_id, title, body, moment_on, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (user["id"], title, body, moment_on, database.now_iso())
        )
        entry_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM journal_entries WHERE id = ?", (entry_id,)).fetchone()
    return dict(row)


def delete_journal(user, entry_id: int):
    _require_plus(user, "The milestone journal is part of Mama Plus.")
    with database.connection() as db:
        owned = db.execute(
            "SELECT 1 FROM journal_entries WHERE id = ? AND user_id = ?",
            (entry_id, user["id"])
        ).fetchone()
        if not owned:
            raise HTTPException(status_code=404, detail="That moment is not in your journal.")
        db.execute("DELETE FROM journal_entries WHERE id = ?", (entry_id,))


def _require_plus(user, message: str):
    if effective_plan(user) != "plus":
        raise HTTPException(status_code=402, detail=message)


def assert_circle_capacity(db, user_id: int | None, display_name: str):
    if not user_id:
        return
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user or effective_plan(user) == "plus":
        return
    count = db.execute(
        "SELECT COUNT(*) FROM circle_members WHERE user_id = ?",
        (user_id,)
    ).fetchone()[0]
    if count >= FREE_CIRCLES:
        raise HTTPException(
            status_code=402,
            detail="A Village account can sit in two circles. Mama Plus opens the rest of the village."
        )


def assert_post_capacity(db, user_id: int | None, author_name: str):
    if not user_id:
        return
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user or effective_plan(user) == "plus":
        return
    since = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(timespec="seconds")
    count = db.execute(
        "SELECT COUNT(*) FROM posts WHERE author_name = ? COLLATE NOCASE AND created_at >= ?",
        (author_name, since)
    ).fetchone()[0]
    if count >= FREE_POSTS:
        raise HTTPException(
            status_code=402,
            detail="You have shared 8 times this month. Mama Plus keeps the conversation open."
        )


def assert_request_capacity(db, user_id: int | None, requester_name: str):
    if not user_id:
        return
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    plan = effective_plan(user) if user else "free"
    cap = PLUS_REQUESTS if plan == "plus" else FREE_REQUESTS
    count = db.execute(
        """SELECT COUNT(*) FROM resource_requests
        WHERE requester_name = ? COLLATE NOCASE AND status IN ('pending', 'accepted')""",
        (requester_name,)
    ).fetchone()[0]
    if count >= cap:
        if plan == "plus":
            detail = "You already have three open requests. Finish one handover so another mama can be next."
        else:
            detail = "A Village account can have one open request at a time, so items keep moving. Mama Plus allows three."
        raise HTTPException(status_code=402, detail=detail)


def assert_private_circle(user_id: int | None):
    if not user_id or plan_for(user_id) != "plus":
        raise HTTPException(
            status_code=402,
            detail="Private circles are part of Mama Plus. They stay between the mamas you invite."
        )


def add_notice(db, user_id, kind, title, body, target_page, target_tab, source_key, target_id=""):
    if not user_id or not source_key:
        return
    db.execute(
        """INSERT OR IGNORE INTO notices
        (user_id, kind, title, body, target_page, target_tab, target_id, source_key, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, kind, title, body, target_page, target_tab, target_id or "", source_key, database.now_iso())
    )


def _audience(db, circle_id=None):
    if not circle_id:
        return db.execute("SELECT id, name FROM users").fetchall()
    circle = db.execute("SELECT visibility FROM circles WHERE id = ?", (circle_id,)).fetchone()
    if not circle:
        return []
    if circle["visibility"] != "private":
        return db.execute("SELECT id, name FROM users").fetchall()
    return db.execute(
        """SELECT DISTINCT u.id, u.name FROM users u
        JOIN circle_members m ON m.circle_id = ?
        WHERE m.user_id = u.id OR m.display_name = u.name COLLATE NOCASE""",
        (circle_id,)
    ).fetchall()


def notify_audience(db, actor_id, actor_name, kind, title, body, target_page, target_tab, source_key, target_id="", circle_id=None):
    for person in _audience(db, circle_id):
        if actor_id and person["id"] == actor_id:
            continue
        if actor_name and person["name"].casefold() == actor_name.casefold():
            continue
        add_notice(db, person["id"], kind, title, body, target_page, target_tab, source_key, target_id)


def _user_id_for_name(db, name: str):
    if not name:
        return None
    row = db.execute(
        "SELECT id FROM users WHERE name = ? COLLATE NOCASE ORDER BY id LIMIT 1",
        (name,)
    ).fetchone()
    return row["id"] if row else None


def notice_host_reply(db, asker_id, replier_id, replier_name, session_title, reply_id):
    if not asker_id or asker_id == replier_id:
        return
    add_notice(
        db,
        asker_id,
        "host_reply",
        f"{replier_name} replied",
        f'There is an answer on "{session_title}". It is a reminder, not a diagnosis.',
        "well",
        "ask",
        f"host_reply:{reply_id}"
    )


def notice_clinician_reply(db, asker_id, replier_id, replier_name, clinician_name, reply_id):
    if not asker_id or asker_id == replier_id:
        return
    add_notice(
        db,
        asker_id,
        "clinician_reply",
        f"{clinician_name} has a reply",
        f"{replier_name} wrote back for {clinician_name}. It is a reminder, not a diagnosis.",
        "well",
        "experts",
        f"clinician_reply:{reply_id}"
    )


def notice_item_offered(db, owner_name, title, resource_id):
    notify_audience(
        db,
        _user_id_for_name(db, owner_name),
        owner_name,
        "item_offered",
        f"{owner_name} offered an item",
        f'"{title}" is on Mama Share.',
        "share",
        "browse",
        f"item_offered:{resource_id}"
    )


def notice_request_received(db, owner_name, requester_id, requester_name, title, request_id):
    owner_id = _user_id_for_name(db, owner_name)
    if not owner_id or owner_id == requester_id:
        return
    if requester_name and owner_name.casefold() == requester_name.casefold():
        return
    add_notice(
        db,
        owner_id,
        "request_received",
        f"{requester_name} asked for an item",
        f'"{title}" is waiting for you to accept or decline.',
        "share",
        "requests",
        f"request_received:{request_id}"
    )


def notice_request_declined(db, requester_id, requester_name, actor_id, owner_name, title, request_id):
    if not requester_id and requester_name:
        requester_id = _user_id_for_name(db, requester_name)
    if not requester_id or requester_id == actor_id:
        return
    add_notice(
        db,
        requester_id,
        "request_declined",
        f"{owner_name} cannot pass that on",
        f'"{title}" will not come to you.',
        "share",
        "requests",
        f"request_declined:{request_id}"
    )


def notice_request_withdrawn(db, owner_name, requester_id, requester_name, title, request_id):
    owner_id = _user_id_for_name(db, owner_name)
    if not owner_id or owner_id == requester_id:
        return
    add_notice(
        db,
        owner_id,
        "request_withdrawn",
        f"{requester_name} withdrew a request",
        f'The ask for "{title}" is closed.',
        "share",
        "requests",
        f"request_withdrawn:{request_id}"
    )


def notice_gathering(db, circle_id, host_name, title, event_id):
    circle = db.execute("SELECT name FROM circles WHERE id = ?", (circle_id,)).fetchone()
    circle_name = circle["name"] if circle else "a circle"
    notify_audience(
        db,
        _user_id_for_name(db, host_name),
        host_name,
        "gathering",
        f"{host_name} set a gathering",
        f'"{title}" is in {circle_name}.',
        "circles",
        "events",
        f"gathering:{event_id}",
        circle_id,
        circle_id
    )


def notice_circle_opened(db, creator_id, creator_name, circle_id, name, visibility):
    if visibility != "public":
        return
    notify_audience(
        db,
        creator_id,
        creator_name,
        "circle_opened",
        f"{creator_name} opened a circle",
        f'"{name}" is open to the village.',
        "circles",
        "communities",
        f"circle_opened:{circle_id}",
        circle_id
    )


def notice_rsvp(db, event_id, display_name):
    event = db.execute(
        "SELECT title, host_name, circle_id FROM community_events WHERE id = ?",
        (event_id,)
    ).fetchone()
    if not event:
        return
    host_id = _user_id_for_name(db, event["host_name"])
    guest_id = _user_id_for_name(db, display_name)
    if not host_id or host_id == guest_id:
        return
    if event["host_name"].casefold() == display_name.casefold():
        return
    add_notice(
        db,
        host_id,
        "rsvp",
        f"{display_name} is coming",
        f'They will be at "{event["title"]}".',
        "circles",
        "events",
        f"rsvp:{event_id}:{display_name.casefold()}",
        event["circle_id"]
    )


def notice_request_accepted(db, requester_id, actor_id, owner_name, title, request_id, requester_name=""):
    if not requester_id and requester_name:
        requester_id = _user_id_for_name(db, requester_name)
    if not requester_id or requester_id == actor_id:
        return
    add_notice(
        db,
        requester_id,
        "request_accepted",
        f"{owner_name} accepted your request",
        f'"{title}" is ready for a handover. Agree a public place and time.',
        "share",
        "requests",
        f"request_accepted:{request_id}"
    )


def list_notices(user) -> list:
    with database.connection() as db:
        rows = db.execute(
            """SELECT id, kind, title, body, target_page, target_tab, target_id, read_at, created_at
            FROM notices WHERE user_id = ?
            ORDER BY CASE WHEN read_at IS NULL THEN 0 ELSE 1 END, created_at DESC, id DESC
            LIMIT 20""",
            (user["id"],)
        ).fetchall()
    return [dict(row) for row in rows]


def mark_notice_read(user, notice_id: int) -> dict:
    with database.connection() as db:
        row = db.execute(
            "SELECT id, read_at FROM notices WHERE id = ? AND user_id = ?",
            (notice_id, user["id"])
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="That notice was not found.")
        if not row["read_at"]:
            db.execute(
                "UPDATE notices SET read_at = ? WHERE id = ?",
                (database.now_iso(), notice_id)
            )
        updated = db.execute(
            """SELECT id, kind, title, body, target_page, target_tab, target_id, read_at, created_at
            FROM notices WHERE id = ?""",
            (notice_id,)
        ).fetchone()
    return dict(updated)


def backfill_notices(db):
    host_rows = db.execute(
        """SELECT q.user_id, r.id AS reply_id, r.author_name, s.title
        FROM expert_replies r
        JOIN expert_questions q ON q.id = r.question_id
        JOIN expert_sessions s ON s.id = q.session_id
        WHERE r.from_host = 1 AND q.user_id IS NOT NULL"""
    ).fetchall()
    for row in host_rows:
        notice_host_reply(
            db,
            row["user_id"],
            _user_id_for_name(db, row["author_name"]),
            row["author_name"],
            row["title"],
            row["reply_id"]
        )
    clinician_rows = db.execute(
        """SELECT q.user_id, r.id AS reply_id, r.author_name, c.name AS clinician_name
        FROM clinician_replies r
        JOIN clinician_questions q ON q.id = r.question_id
        JOIN clinicians c ON c.id = q.clinician_id
        WHERE q.user_id IS NOT NULL"""
    ).fetchall()
    for row in clinician_rows:
        notice_clinician_reply(
            db,
            row["user_id"],
            _user_id_for_name(db, row["author_name"]),
            row["author_name"],
            row["clinician_name"],
            row["reply_id"]
        )
    request_rows = db.execute(
        """SELECT rr.id, rr.user_id, rr.requester_name, r.title, r.owner_name
        FROM resource_requests rr
        JOIN resources r ON r.id = rr.resource_id
        WHERE rr.status = 'accepted'"""
    ).fetchall()
    for row in request_rows:
        notice_request_accepted(
            db,
            row["user_id"],
            _user_id_for_name(db, row["owner_name"]),
            row["owner_name"],
            row["title"],
            row["id"],
            row["requester_name"]
        )


def home_for(user) -> dict:
    hour = datetime.now(KENYA).hour
    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"
    now = database.now_iso()
    with database.connection() as db:
        events = db.execute(
            """SELECT e.id, e.circle_id, e.host_name, e.title, e.description, e.starts_at,
                e.event_format, e.location, c.name AS circle_name,
                CASE WHEN EXISTS (
                    SELECT 1 FROM circle_members member
                    WHERE member.circle_id = c.id AND member.display_name = ? COLLATE NOCASE
                ) THEN 0 ELSE 1 END AS suggested
            FROM community_events e
            JOIN circles c ON c.id = e.circle_id
            WHERE e.starts_at > ?
                AND (
                    c.visibility = 'public'
                    OR EXISTS (
                        SELECT 1 FROM circle_members member
                        WHERE member.circle_id = c.id AND member.display_name = ? COLLATE NOCASE
                    )
                )
            ORDER BY e.starts_at
            LIMIT 5""",
            (user["name"], now, user["name"])
        ).fetchall()
        upcoming = [dict(row) for row in events]
        mine = db.execute(
            """SELECT c.id, c.name, c.stage, c.short_name
            FROM circles c
            JOIN circle_members m ON m.circle_id = c.id
            WHERE m.display_name = ? COLLATE NOCASE
            ORDER BY c.name""",
            (user["name"],)
        ).fetchall()
        suggestions = []
        if not mine:
            suggestions = db.execute(
                """SELECT id, name, stage, short_name, description FROM circles
                WHERE visibility = 'public'
                ORDER BY CASE WHEN stage = ? THEN 0 ELSE 1 END, name LIMIT 3""",
                (_stage_family(user["stage"]),)
            ).fetchall()
        share = _spotlight(db, user)
    return {
        "greeting": greeting,
        "prompt": PROMPTS[datetime.now(KENYA).toordinal() % len(PROMPTS)],
        "next_event": upcoming[0] if upcoming else None,
        "upcoming_events": upcoming,
        "circles": [dict(row) for row in mine],
        "suggestions": [dict(row) for row in suggestions],
        "spotlight": share,
        "usage": usage_for(user)
    }


def _child_status_for(stage: str) -> str:
    if stage in {"Newborn", "First year", "Toddler"}:
        return "born"
    return "expecting"


def _stage_from_child(child_status: str, child_born_on: str, stage: str) -> str:
    if child_status == "expecting":
        return "Pregnancy"
    if child_status == "born" and child_born_on:
        born = date.fromisoformat(child_born_on)
        days = (date.today() - born).days
        if days < 90:
            return "Newborn"
        if days < 365:
            return "First year"
        return "Toddler"
    return stage or "Newborn"


def _clean_day(value: str, label: str, future: bool) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    try:
        day = date.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Enter a real {label}.") from None
    today = date.today()
    if future:
        if day < today - timedelta(days=21) or day > today + timedelta(days=280):
            raise HTTPException(status_code=400, detail="Choose a due date in this pregnancy.")
    elif day > today:
        raise HTTPException(status_code=400, detail="The birth date cannot be in the future.")
    elif day < today - timedelta(days=365 * 6):
        raise HTTPException(status_code=400, detail="This village keeps schedules for children up to about six years.")
    return day.isoformat()


def _stage_family(stage: str) -> str:
    if stage == "Pregnancy":
        return "Pregnancy"
    if stage in {"Newborn", "First year"}:
        return "Postpartum"
    if stage == "Caregiver":
        return "All stages"
    return "First-time parents"


def _spotlight(db, user):
    plan = effective_plan(user)
    rows = db.execute(
        """SELECT * FROM resources WHERE status = 'available'
        ORDER BY created_at DESC, id DESC LIMIT 8"""
    ).fetchall()
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=12)).isoformat(timespec="seconds")
    for row in rows:
        item = dict(row)
        fresh = item["created_at"] > cutoff and item["owner_name"].casefold() != user["name"].casefold()
        if fresh and plan != "plus":
            continue
        item["preview_only"] = False
        item["preview_hours"] = 0
        item["preview_minutes"] = 0
        return item
    if rows and plan != "plus":
        item = dict(rows[0])
        item["preview_only"] = True
        item["description"] = ""
        item["location"] = ""
        from ..resource_exchange.service import preview_remaining
        hours, minutes = preview_remaining(item["created_at"])
        item["preview_hours"] = hours
        item["preview_minutes"] = minutes
        return item
    return None


def ensure_demo_accounts(db):
    demos = [
        ("Amina", "amina@malezi.test", "welcome123", "Pregnancy", "Due in June", "free", None, 0),
        ("Njeri", "njeri@malezi.test", "welcome123", "Newborn", "Six weeks in", "plus",
         (datetime.now(timezone.utc) + timedelta(days=365)).isoformat(timespec="seconds"), 0),
        ("Care Desk", "care@malezi.test", "village-care", "Caregiver", "Looks after the village", "plus",
         (datetime.now(timezone.utc) + timedelta(days=365)).isoformat(timespec="seconds"), 1)
    ]
    for name, email, password, stage, note, plan, until, moderator in demos:
        if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
            continue
        db.execute(
            """INSERT INTO users
            (name, email, password_hash, stage, stage_note, plan, plan_until, is_moderator, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, email, hash_password(password), stage, note, plan, until, moderator, database.now_iso())
        )
