from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from ... import database
from ..accounts.service import PRICES, effective_plan, notice_clinician_reply, notice_host_reply, record_payment


def add_checkin(user, mood: str, note: str, recorded_on: str) -> dict:
    with database.connection() as db:
        db.execute(
            """INSERT INTO wellbeing_checkins (user_id, mood, note, recorded_on, created_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, recorded_on) DO UPDATE SET
                mood = excluded.mood,
                note = excluded.note,
                created_at = excluded.created_at""",
            (user["id"], mood, note, recorded_on, database.now_iso())
        )
        row = db.execute(
            "SELECT * FROM wellbeing_checkins WHERE user_id = ? AND recorded_on = ?",
            (user["id"], recorded_on)
        ).fetchone()
    return dict(row)


def list_checkins(user) -> dict:
    with database.connection() as db:
        rows = db.execute(
            """SELECT id, mood, note, recorded_on, created_at
            FROM wellbeing_checkins WHERE user_id = ?
            ORDER BY recorded_on DESC, id DESC""",
            (user["id"],)
        ).fetchall()
    entries = [dict(row) for row in rows]
    counts = {}
    for entry in entries:
        counts[entry["mood"]] = counts.get(entry["mood"], 0) + 1
    return {"entries": entries, "counts": counts}


def list_stories() -> list:
    with database.connection() as db:
        stories = db.execute(
            "SELECT * FROM wellbeing_stories ORDER BY created_at DESC, id DESC"
        ).fetchall()
        replies = db.execute(
            "SELECT * FROM wellbeing_story_replies ORDER BY created_at, id"
        ).fetchall()
    replies_by_story = {}
    for reply in replies:
        item = dict(reply)
        item["author_role"] = "mother"
        replies_by_story.setdefault(item["story_id"], []).append(item)
    payload = []
    for story in stories:
        item = dict(story)
        item["replies"] = replies_by_story.get(item["id"], [])
        payload.append(item)
    return payload


def add_story(user, title: str, body: str) -> dict:
    with database.connection() as db:
        db.execute(
            """INSERT INTO wellbeing_stories (user_id, author_name, title, body, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (user["id"], user["name"], title, body, database.now_iso())
        )
        story_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM wellbeing_stories WHERE id = ?", (story_id,)).fetchone()
    item = dict(row)
    item["replies"] = []
    return item


def reply_to_story(user, story_id: int, body: str) -> dict:
    with database.connection() as db:
        story = db.execute("SELECT id FROM wellbeing_stories WHERE id = ?", (story_id,)).fetchone()
        if not story:
            raise HTTPException(status_code=404, detail="That story was not found.")
        db.execute(
            """INSERT INTO wellbeing_story_replies (story_id, user_id, author_name, body, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (story_id, user["id"], user["name"], body, database.now_iso())
        )
        reply_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM wellbeing_story_replies WHERE id = ?", (reply_id,)).fetchone()
    result = dict(row)
    result["author_role"] = "mother"
    return result


def list_sessions() -> list:
    with database.connection() as db:
        sessions = db.execute(
            "SELECT * FROM expert_sessions ORDER BY starts_at, id"
        ).fetchall()
        questions = db.execute(
            "SELECT * FROM expert_questions ORDER BY created_at, id"
        ).fetchall()
        replies = db.execute(
            "SELECT * FROM expert_replies ORDER BY created_at, id"
        ).fetchall()
    replies_by_question = {}
    for reply in replies:
        item = dict(reply)
        item["from_host"] = bool(item["from_host"])
        replies_by_question.setdefault(item["question_id"], []).append(item)
    questions_by_session = {}
    for question in questions:
        item = dict(question)
        item["replies"] = replies_by_question.get(item["id"], [])
        questions_by_session.setdefault(item["session_id"], []).append(item)
    payload = []
    for session in sessions:
        item = dict(session)
        item["verified"] = bool(item["verified"])
        item["credential_label"] = "Verified expert" if item["verified"] else "Credentials not verified"
        item["questions"] = questions_by_session.get(item["id"], [])
        payload.append(item)
    return payload


def ask_question(user, session_id: int, body: str) -> dict:
    with database.connection() as db:
        session = db.execute("SELECT id FROM expert_sessions WHERE id = ?", (session_id,)).fetchone()
        if not session:
            raise HTTPException(status_code=404, detail="That session was not found.")
        db.execute(
            """INSERT INTO expert_questions (session_id, user_id, author_name, body, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (session_id, user["id"], user["name"], body, database.now_iso())
        )
        question_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM expert_questions WHERE id = ?", (question_id,)).fetchone()
    return dict(row)


def reply_to_question(user, question_id: int, body: str) -> dict:
    with database.connection() as db:
        question = db.execute(
            """SELECT q.id, q.user_id, s.host_name, s.title FROM expert_questions q
            JOIN expert_sessions s ON s.id = q.session_id
            WHERE q.id = ?""",
            (question_id,)
        ).fetchone()
        if not question:
            raise HTTPException(status_code=404, detail="That question was not found.")
        is_host = question["host_name"].casefold() == user["name"].casefold() or bool(user["is_moderator"])
        if not is_host:
            raise HTTPException(
                status_code=403,
                detail="Only the session host, or the care desk, can answer. Other mothers reply under Stories."
            )
        db.execute(
            """INSERT INTO expert_replies (question_id, author_name, body, from_host, created_at)
            VALUES (?, ?, ?, 1, ?)""",
            (question_id, user["name"], body, database.now_iso())
        )
        reply_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        notice_host_reply(
            db,
            question["user_id"],
            user["id"],
            user["name"],
            question["title"],
            reply_id
        )
        row = db.execute("SELECT * FROM expert_replies WHERE id = ?", (reply_id,)).fetchone()
    result = dict(row)
    result["from_host"] = True
    return result


def list_clinicians(user=None) -> list:
    plus = effective_plan(user) == "plus"
    now = database.now_iso()
    with database.connection() as db:
        clinicians = db.execute(
            """SELECT * FROM clinicians
            ORDER BY CASE WHEN featured_until IS NOT NULL AND featured_until > ? THEN 0 ELSE 1 END, name""",
            (now,)
        ).fetchall()
        questions = db.execute(
            "SELECT * FROM clinician_questions ORDER BY created_at, id"
        ).fetchall()
        replies = db.execute(
            "SELECT * FROM clinician_replies ORDER BY created_at, id"
        ).fetchall()
    replies_by_question = {}
    for reply in replies:
        item = dict(reply)
        replies_by_question.setdefault(item["question_id"], []).append(item)
    questions_by_clinician = {}
    for question in questions:
        item = dict(question)
        item["replies"] = replies_by_question.get(item["id"], [])
        questions_by_clinician.setdefault(item["clinician_id"], []).append(item)
    payload = []
    for clinician in clinicians:
        item = dict(clinician)
        until = item.get("featured_until")
        item["is_featured"] = bool(until and until > now)
        item["verified"] = bool(item["verified"])
        item["credential_label"] = "Verified expert" if item["verified"] else "Credentials not verified"
        item["prep_locked"] = not plus
        if item["prep_locked"]:
            item["prep_note"] = ""
        item["questions"] = questions_by_clinician.get(item["id"], [])
        payload.append(item)
    return payload


def ask_clinician(user, clinician_id: int, body: str) -> dict:
    if effective_plan(user) != "plus":
        raise HTTPException(
            status_code=402,
            detail="Asking a clinician is part of Mama Plus. Questions for a host session stay open to the village."
        )
    with database.connection() as db:
        clinician = db.execute("SELECT id FROM clinicians WHERE id = ?", (clinician_id,)).fetchone()
        if not clinician:
            raise HTTPException(status_code=404, detail="That clinician was not found.")
        db.execute(
            """INSERT INTO clinician_questions (clinician_id, user_id, author_name, body, created_at)
            VALUES (?, ?, ?, ?, ?)""",
            (clinician_id, user["id"], user["name"], body, database.now_iso())
        )
        question_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        row = db.execute("SELECT * FROM clinician_questions WHERE id = ?", (question_id,)).fetchone()
    return dict(row)


def reply_to_clinician(user, question_id: int, body: str) -> dict:
    if not user["is_moderator"]:
        raise HTTPException(status_code=403, detail="Only the care desk can post a clinician's written reply.")
    with database.connection() as db:
        question = db.execute(
            """SELECT q.id, q.user_id, c.name AS clinician_name
            FROM clinician_questions q
            JOIN clinicians c ON c.id = q.clinician_id
            WHERE q.id = ?""",
            (question_id,)
        ).fetchone()
        if not question:
            raise HTTPException(status_code=404, detail="That question was not found.")
        db.execute(
            """INSERT INTO clinician_replies (question_id, author_name, body, created_at)
            VALUES (?, ?, ?, ?)""",
            (question_id, user["name"], body, database.now_iso())
        )
        reply_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        notice_clinician_reply(
            db,
            question["user_id"],
            user["id"],
            user["name"],
            question["clinician_name"],
            reply_id
        )
        row = db.execute("SELECT * FROM clinician_replies WHERE id = ?", (reply_id,)).fetchone()
    return dict(row)


def verify_clinician(user, clinician_id: int) -> dict:
    if not user["is_moderator"]:
        raise HTTPException(status_code=403, detail="Only the care desk can verify credentials.")
    with database.connection() as db:
        clinician = db.execute("SELECT id FROM clinicians WHERE id = ?", (clinician_id,)).fetchone()
        if not clinician:
            raise HTTPException(status_code=404, detail="That clinician was not found.")
        db.execute("UPDATE clinicians SET verified = 1 WHERE id = ?", (clinician_id,))
    matched = next(item for item in list_clinicians(user) if item["id"] == clinician_id)
    return matched


def feature_clinician(user, clinician_id: int) -> dict:
    with database.connection() as db:
        clinician = db.execute("SELECT * FROM clinicians WHERE id = ?", (clinician_id,)).fetchone()
        if not clinician:
            raise HTTPException(status_code=404, detail="That clinician was not found.")
        start = datetime.now(timezone.utc)
        if clinician["featured_until"]:
            current = datetime.fromisoformat(clinician["featured_until"])
            if current.tzinfo is None:
                current = current.replace(tzinfo=timezone.utc)
            if current > start:
                start = current
        until = (start + timedelta(days=30)).isoformat(timespec="seconds")
        db.execute("UPDATE clinicians SET featured_until = ? WHERE id = ?", (until, clinician_id))
        record_payment(
            db,
            user["id"],
            "expert",
            PRICES["expert"],
            f"Featured {clinician['name']} for 30 days"
        )
    return {"clinician_id": clinician_id, "featured_until": until, "amount_kes": PRICES["expert"]}


def verify_session(user, session_id: int) -> dict:
    if not user["is_moderator"]:
        raise HTTPException(status_code=403, detail="Only the care desk can verify credentials.")
    with database.connection() as db:
        session = db.execute("SELECT id FROM expert_sessions WHERE id = ?", (session_id,)).fetchone()
        if not session:
            raise HTTPException(status_code=404, detail="That session was not found.")
        db.execute("UPDATE expert_sessions SET verified = 1 WHERE id = ?", (session_id,))
    matched = next(item for item in list_sessions() if item["id"] == session_id)
    return matched
