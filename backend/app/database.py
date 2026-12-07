import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path


DB_PATH = Path(
    os.getenv("MALEZI_DATABASE_PATH", Path(__file__).resolve().parents[1] / "data" / "malezi.sqlite3")
)


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def connection():
    db = connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def init_db():
    with connection() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS circles (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                short_name TEXT NOT NULL,
                stage TEXT NOT NULL,
                description TEXT NOT NULL,
                welcome_message TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS circle_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                circle_id TEXT NOT NULL REFERENCES circles(id) ON DELETE CASCADE,
                display_name TEXT NOT NULL,
                joined_at TEXT NOT NULL,
                UNIQUE(circle_id, display_name)
            );
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                circle_id TEXT NOT NULL REFERENCES circles(id) ON DELETE CASCADE,
                author_name TEXT NOT NULL,
                post_type TEXT NOT NULL DEFAULT 'story',
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'visible'
            );
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'visible'
            );
            CREATE TABLE IF NOT EXISTS content_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_type TEXT NOT NULL CHECK(target_type IN ('post', 'comment')),
                target_id INTEGER NOT NULL,
                reporter_name TEXT NOT NULL COLLATE NOCASE,
                reason TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open', 'reviewed', 'dismissed')),
                resolution_action TEXT,
                moderator_name TEXT,
                created_at TEXT NOT NULL,
                resolved_at TEXT,
                UNIQUE(reporter_name, target_type, target_id)
            );
            CREATE INDEX IF NOT EXISTS idx_content_reports_status
                ON content_reports (status, created_at);
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_name TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                condition TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'available',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resource_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id INTEGER NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
                requester_name TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS community_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                circle_id TEXT NOT NULL REFERENCES circles(id) ON DELETE CASCADE,
                host_name TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                starts_at TEXT NOT NULL,
                event_format TEXT NOT NULL,
                location TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS event_rsvps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL REFERENCES community_events(id) ON DELETE CASCADE,
                display_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(event_id, display_name)
            );
            CREATE UNIQUE INDEX IF NOT EXISTS idx_event_rsvps_name
                ON event_rsvps (event_id, display_name COLLATE NOCASE);
            """
        )
        post_columns = {row["name"] for row in db.execute("PRAGMA table_info(posts)")}
        if "post_type" not in post_columns:
            db.execute("ALTER TABLE posts ADD COLUMN post_type TEXT NOT NULL DEFAULT 'story'")
        if "status" not in post_columns:
            db.execute("ALTER TABLE posts ADD COLUMN status TEXT NOT NULL DEFAULT 'visible'")
        comment_columns = {row["name"] for row in db.execute("PRAGMA table_info(comments)")}
        if "status" not in comment_columns:
            db.execute("ALTER TABLE comments ADD COLUMN status TEXT NOT NULL DEFAULT 'visible'")
        _seed_circles(db)
        _seed_resources(db)
        _seed_community_event(db)


def _seed_circles(db):
    circles = [
        (
            "expecting-mothers",
            "Expecting Mothers",
            "EM",
            "Pregnancy",
            "A gentle space for questions, little milestones, and the many feelings of expecting.",
            "A warm welcome to every stage of your pregnancy. Share at your own pace."
        ),
        (
            "new-mothers",
            "New Mothers",
            "NM",
            "Postpartum",
            "A kind, honest community for the early days and all the changes that come with them.",
            "There is no one right way to find your rhythm. We are glad you are here."
        ),
        (
            "first-time-mothers",
            "First-Time Mothers",
            "1M",
            "First-time parents",
            "Connect with mothers learning as they go, one new experience at a time.",
            "Questions belong here. So do the small wins and the days that feel bigger."
        )
    ]
    db.executemany(
        """INSERT OR IGNORE INTO circles
        (id, name, short_name, stage, description, welcome_message)
        VALUES (?, ?, ?, ?, ?, ?)""",
        circles
    )
    if db.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0:
        now = now_iso()
        db.execute(
            """INSERT INTO posts
            (circle_id, author_name, post_type, title, body, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                "expecting-mothers",
                "Wanjiku",
                "question",
                "What helped you feel ready for your first visit?",
                "I have my first clinic visit coming up and I am making a little list of questions. What did you find useful to ask? I know every experience is different.",
                now
            )
        )
        post_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.execute(
            "INSERT INTO comments (post_id, author_name, body, created_at) VALUES (?, ?, ?, ?)",
            (post_id, "Akinyi", "Writing my questions down beforehand helped me remember what mattered to me.", now)
        )


def _seed_community_event(db):
    if db.execute("SELECT COUNT(*) FROM community_events").fetchone()[0] == 0:
        starts_at = (datetime.now(timezone.utc) + timedelta(days=7)).replace(
            hour=15, minute=0, second=0, microsecond=0
        )
        db.execute(
            """INSERT INTO community_events
            (circle_id, host_name, title, description, starts_at, event_format, location, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "expecting-mothers",
                "Malezi Kijiji",
                "A gentle pregnancy check-in",
                "A welcoming demo meetup to share experiences, ask questions, or simply listen.",
                starts_at.isoformat(),
                "Online",
                "Online community room (demo)",
                now_iso()
            )
        )


def _seed_resources(db):
    resources = [
        ("Zawadi", "Soft cotton baby wraps", "Baby clothes", "Gently used", "Three clean wraps, suitable for a newborn.", "Kilimani"),
        ("Nyambura", "Pack of newborn diapers", "Diapers", "New", "Unopened pack. Size newborn.", "South B"),
        ("Fatuma", "Knitted baby blanket", "Blankets", "Gently used", "A warm, freshly washed blanket in good condition.", "Eastleigh"),
        ("Mercy", "Maternity tops, size M", "Maternity wear", "Gently used", "Two comfortable tops with room to grow.", "Westlands"),
        ("Halima", "Manual feeding bottles", "Feeding", "New", "Two unused bottles still in their packaging.", "Parklands"),
        ("Wanjiru", "Baby bath and care set", "Baby care", "Gently used", "Clean bath support and a small storage caddy.", "Ngara")
    ]
    if db.execute("SELECT COUNT(*) FROM resources").fetchone()[0] == 0:
        db.executemany(
            """INSERT INTO resources
            (owner_name, title, category, condition, description, location, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [(*resource, now_iso()) for resource in resources]
        )
