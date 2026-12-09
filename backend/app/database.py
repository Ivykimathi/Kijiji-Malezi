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
                welcome_message TEXT NOT NULL,
                visibility TEXT NOT NULL DEFAULT 'public',
                is_featured INTEGER NOT NULL DEFAULT 0,
                featured_until TEXT
            );
            CREATE TABLE IF NOT EXISTS circle_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                circle_id TEXT NOT NULL REFERENCES circles(id) ON DELETE CASCADE,
                display_name TEXT NOT NULL,
                joined_at TEXT NOT NULL,
                user_id INTEGER,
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
                offer_type TEXT NOT NULL DEFAULT 'donate',
                price_kes INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resource_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id INTEGER NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
                requester_name TEXT NOT NULL,
                user_id INTEGER,
                note TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                handover_note TEXT NOT NULL DEFAULT '',
                delivery_method TEXT NOT NULL DEFAULT 'meet',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS wellbeing_checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                mood TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                recorded_on TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS expert_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                host_name TEXT NOT NULL,
                credential TEXT NOT NULL,
                verified INTEGER NOT NULL DEFAULT 0,
                starts_at TEXT NOT NULL,
                topic TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS expert_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL REFERENCES expert_sessions(id) ON DELETE CASCADE,
                user_id INTEGER,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS expert_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL REFERENCES expert_questions(id) ON DELETE CASCADE,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
                from_host INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS wellbeing_stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                author_name TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clinicians (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                credential TEXT NOT NULL,
                verified INTEGER NOT NULL DEFAULT 0,
                town TEXT NOT NULL,
                topics TEXT NOT NULL,
                prep_note TEXT NOT NULL,
                featured_until TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clinician_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clinician_id INTEGER NOT NULL REFERENCES clinicians(id) ON DELETE CASCADE,
                user_id INTEGER,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clinician_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL REFERENCES clinician_questions(id) ON DELETE CASCADE,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS wellbeing_story_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                story_id INTEGER NOT NULL REFERENCES wellbeing_stories(id) ON DELETE CASCADE,
                user_id INTEGER,
                author_name TEXT NOT NULL,
                body TEXT NOT NULL,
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
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                stage TEXT NOT NULL DEFAULT 'Pregnancy',
                stage_note TEXT NOT NULL DEFAULT '',
                parent_role TEXT NOT NULL DEFAULT '',
                child_status TEXT NOT NULL DEFAULT '',
                due_on TEXT NOT NULL DEFAULT '',
                child_born_on TEXT NOT NULL DEFAULT '',
                plan TEXT NOT NULL DEFAULT 'free',
                plan_until TEXT,
                is_moderator INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS journal_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                moment_on TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS gifts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_user_id INTEGER NOT NULL REFERENCES users(id),
                recipient_email TEXT NOT NULL,
                recipient_user_id INTEGER,
                months INTEGER NOT NULL,
                amount_kes INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                applied_at TEXT
            );
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                kind TEXT NOT NULL,
                amount_kes INTEGER NOT NULL,
                detail TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS saved_resources (
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                resource_id INTEGER NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
                created_at TEXT NOT NULL,
                PRIMARY KEY (user_id, resource_id)
            );
            CREATE TABLE IF NOT EXISTS notices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                target_page TEXT NOT NULL,
                target_tab TEXT NOT NULL DEFAULT '',
                source_key TEXT NOT NULL,
                read_at TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(user_id, source_key)
            );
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
        circle_columns = {row["name"] for row in db.execute("PRAGMA table_info(circles)")}
        if "visibility" not in circle_columns:
            db.execute("ALTER TABLE circles ADD COLUMN visibility TEXT NOT NULL DEFAULT 'public'")
        if "is_featured" not in circle_columns:
            db.execute("ALTER TABLE circles ADD COLUMN is_featured INTEGER NOT NULL DEFAULT 0")
        if "featured_until" not in circle_columns:
            db.execute("ALTER TABLE circles ADD COLUMN featured_until TEXT")
        member_columns = {row["name"] for row in db.execute("PRAGMA table_info(circle_members)")}
        notice_columns = {row["name"] for row in db.execute("PRAGMA table_info(notices)")}
        if "target_id" not in notice_columns:
            db.execute("ALTER TABLE notices ADD COLUMN target_id TEXT NOT NULL DEFAULT ''")
        if "user_id" not in member_columns:
            db.execute("ALTER TABLE circle_members ADD COLUMN user_id INTEGER")
        request_columns = {row["name"] for row in db.execute("PRAGMA table_info(resource_requests)")}
        if "handover_note" not in request_columns:
            db.execute("ALTER TABLE resource_requests ADD COLUMN handover_note TEXT NOT NULL DEFAULT ''")
        if "user_id" not in request_columns:
            db.execute("ALTER TABLE resource_requests ADD COLUMN user_id INTEGER")
        if "delivery_method" not in request_columns:
            db.execute(
                "ALTER TABLE resource_requests ADD COLUMN delivery_method TEXT NOT NULL DEFAULT 'meet'"
            )
        resource_columns = {row["name"] for row in db.execute("PRAGMA table_info(resources)")}
        if "offer_type" not in resource_columns:
            db.execute("ALTER TABLE resources ADD COLUMN offer_type TEXT NOT NULL DEFAULT 'donate'")
        if "price_kes" not in resource_columns:
            db.execute("ALTER TABLE resources ADD COLUMN price_kes INTEGER NOT NULL DEFAULT 0")
        user_columns = {row["name"] for row in db.execute("PRAGMA table_info(users)")}
        if "parent_role" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN parent_role TEXT NOT NULL DEFAULT ''")
        if "child_status" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN child_status TEXT NOT NULL DEFAULT ''")
        if "due_on" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN due_on TEXT NOT NULL DEFAULT ''")
        if "child_born_on" not in user_columns:
            db.execute("ALTER TABLE users ADD COLUMN child_born_on TEXT NOT NULL DEFAULT ''")
        duplicates = db.execute(
            """SELECT user_id, recorded_on, MAX(id) AS keep_id
            FROM wellbeing_checkins
            GROUP BY user_id, recorded_on
            HAVING COUNT(*) > 1"""
        ).fetchall()
        for row in duplicates:
            db.execute(
                """DELETE FROM wellbeing_checkins
                WHERE user_id = ? AND recorded_on = ? AND id != ?""",
                (row["user_id"], row["recorded_on"], row["keep_id"])
            )
        db.execute(
            """CREATE UNIQUE INDEX IF NOT EXISTS idx_checkins_user_day
            ON wellbeing_checkins (user_id, recorded_on)"""
        )
        _seed_circles(db)
        _seed_resources(db)
        _seed_community_event(db)
        _seed_expert_sessions(db)
        _seed_sample_host_thread(db)
        _seed_wellbeing_stories(db)
        _seed_clinicians(db)
        from .modules.accounts.service import backfill_notices, ensure_demo_accounts
        ensure_demo_accounts(db)
        _backfill_parent_fields(db)
        backfill_notices(db)


def _backfill_parent_fields(db):
    db.execute(
        """UPDATE users SET parent_role = 'mom'
        WHERE parent_role = '' AND is_moderator = 0"""
    )
    db.execute(
        """UPDATE users SET parent_role = 'staff'
        WHERE is_moderator = 1 AND parent_role IN ('', 'mom')"""
    )
    db.execute(
        """UPDATE users SET child_status = 'expecting'
        WHERE child_status = '' AND stage = 'Pregnancy' AND is_moderator = 0"""
    )
    db.execute(
        """UPDATE users SET child_status = 'born'
        WHERE child_status = '' AND stage IN ('Newborn', 'First year', 'Toddler')"""
    )
    born = (datetime.now(timezone.utc).date() - timedelta(days=42)).isoformat()
    db.execute(
        """UPDATE users
        SET child_status = 'born', child_born_on = ?, parent_role = 'mom', stage = 'Newborn'
        WHERE email = 'njeri@malezi.test' AND child_born_on = ''""",
        (born,)
    )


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
        ),
        (
            "partners-early-weeks",
            "Partners in the early weeks",
            "PW",
            "Fathers & partners",
            "A quiet corner for fathers and partners who are learning the nights alongside a mother.",
            "Come with one practical question. Leave the advice until someone asks."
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
    if db.execute(
        "SELECT COUNT(*) FROM posts WHERE circle_id = ?",
        ("partners-early-weeks",)
    ).fetchone()[0] == 0:
        db.execute(
            """INSERT INTO posts
            (circle_id, author_name, post_type, title, body, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                "partners-early-weeks",
                "Otieno",
                "question",
                "What should I keep within reach for the night feeds?",
                "I want to help at 2am without waking the whole house. A bottle, a cloth, and the light kept low is my guess. What did you actually use?",
                now_iso()
            )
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


def _seed_expert_sessions(db):
    if db.execute("SELECT COUNT(*) FROM expert_sessions").fetchone()[0]:
        return
    soon = (datetime.now(timezone.utc) + timedelta(days=6)).replace(microsecond=0).isoformat()
    later = (datetime.now(timezone.utc) + timedelta(days=13)).replace(microsecond=0).isoformat()
    db.executemany(
        """INSERT INTO expert_sessions
        (title, host_name, credential, verified, starts_at, topic, created_at)
        VALUES (?, ?, ?, 0, ?, ?, ?)""",
        [
            (
                "Questions for the six-week visit",
                "Wanjiru Adeya",
                "Says she is a registered midwife",
                soon,
                "What to ask, and what can wait.",
                now_iso()
            ),
            (
                "Feeding and sleep in the early weeks",
                "Otieno Clinic Circle",
                "Community health volunteer",
                later,
                "Practical questions. This is not a clinic appointment.",
                now_iso()
            )
        ]
    )


def _seed_sample_host_thread(db):
    if db.execute("SELECT COUNT(*) FROM expert_questions").fetchone()[0]:
        return
    session = db.execute(
        "SELECT id, host_name FROM expert_sessions ORDER BY starts_at, id LIMIT 1"
    ).fetchone()
    if not session:
        return
    created = now_iso()
    db.execute(
        """INSERT INTO expert_questions (session_id, user_id, author_name, body, created_at)
        VALUES (?, NULL, ?, ?, ?)""",
        (
            session["id"],
            "Wanjiku",
            "What should I carry so I do not forget the questions I wanted to ask?",
            created
        )
    )
    question_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
    db.execute(
        """INSERT INTO expert_replies (question_id, author_name, body, from_host, created_at)
        VALUES (?, ?, ?, 1, ?)""",
        (
            question_id,
            session["host_name"],
            "A small notebook is enough. Write the answers before you leave the room. This is a way to remember, not a diagnosis.",
            created
        )
    )
    db.execute(
        """INSERT INTO expert_questions (session_id, user_id, author_name, body, created_at)
        VALUES (?, NULL, ?, ?, ?)""",
        (
            session["id"],
            "Achieng",
            "Is it usual to feel unsteady the day after a long clinic visit?",
            created
        )
    )


def _seed_wellbeing_stories(db):
    if db.execute("SELECT COUNT(*) FROM wellbeing_stories").fetchone()[0]:
        return
    created = now_iso()
    stories = [
        (
            "Nyambura",
            "The clinic wait was longer than the visit",
            "I packed a snack and a wrap. The three questions I wrote down were the ones I actually asked. I still felt wobbly on the matatu home, and that was enough for one day."
        ),
        (
            "Fatuma",
            "Night feeds and a cold chapati",
            "Someone left food by the door and did not stay to talk. That helped more than advice. The baby cluster-fed until morning. I am tired, and I am still here."
        )
    ]
    for author_name, title, body in stories:
        db.execute(
            """INSERT INTO wellbeing_stories (user_id, author_name, title, body, created_at)
            VALUES (NULL, ?, ?, ?, ?)""",
            (author_name, title, body, created)
        )
    story_id = db.execute(
        "SELECT id FROM wellbeing_stories WHERE author_name = ? ORDER BY id LIMIT 1",
        ("Nyambura",)
    ).fetchone()[0]
    db.execute(
        """INSERT INTO wellbeing_story_replies (story_id, user_id, author_name, body, created_at)
        VALUES (?, NULL, ?, ?, ?)""",
        (
            story_id,
            "Halima",
            "I started writing three questions the night before. It kept the visit from running away from me.",
            created
        )
    )


def _seed_clinicians(db):
    if db.execute("SELECT COUNT(*) FROM clinicians").fetchone()[0]:
        return
    created = now_iso()
    featured_until = (datetime.now(timezone.utc) + timedelta(days=20)).isoformat(timespec="seconds")
    clinicians = [
        (
            "Wanjiru Adeya",
            "Midwife",
            "Says she is a registered midwife",
            "Nairobi",
            "Six-week visit, questions to write down",
            "Bring the clinic card and two written questions. This prep note is a reminder, not a diagnosis.",
            featured_until
        ),
        (
            "Dr. Leah Kamau",
            "Pediatrician",
            "Says she is a pediatrician",
            "Kisumu",
            "Feeding, fever worries, what can wait",
            "Write what the baby ate and how long the worry has lasted. This prep note is not a diagnosis.",
            None
        ),
        (
            "Neema Kariuki",
            "Lactation counselor",
            "Says she is a lactation counselor",
            "Eastleigh",
            "Latch, night feeds, when to ask for hands-on help",
            "Note which side you started on and whether feeding hurts. This prep note is not a diagnosis.",
            None
        )
    ]
    for name, role, credential, town, topics, prep_note, featured in clinicians:
        db.execute(
            """INSERT INTO clinicians
            (name, role, credential, verified, town, topics, prep_note, featured_until, created_at)
            VALUES (?, ?, ?, 0, ?, ?, ?, ?, ?)""",
            (name, role, credential, town, topics, prep_note, featured, created)
        )
    clinician_id = db.execute(
        "SELECT id FROM clinicians WHERE name = ?",
        ("Wanjiru Adeya",)
    ).fetchone()[0]
    db.execute(
        """INSERT INTO clinician_questions (clinician_id, user_id, author_name, body, created_at)
        VALUES (?, NULL, ?, ?, ?)""",
        (
            clinician_id,
            "Wanjiku",
            "What should I write down before the six-week visit?",
            created
        )
    )
    question_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
    db.execute(
        """INSERT INTO clinician_replies (question_id, author_name, body, created_at)
        VALUES (?, ?, ?, ?)""",
        (
            question_id,
            "Wanjiru Adeya",
            "Two questions you do not want to forget, and the card you were given. This is a reminder, not a diagnosis.",
            created
        )
    )


def _seed_resources(db):
    settled = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat(timespec="seconds")
    resources = [
        ("Zawadi", "Soft cotton baby wraps", "Baby clothes", "Gently used", "Three clean wraps, suitable for a newborn.", "Kilimani", settled),
        ("Nyambura", "Pack of newborn diapers", "Diapers", "New", "Unopened pack. Size newborn.", "South B", settled),
        ("Fatuma", "Knitted baby blanket", "Blankets", "Gently used", "A warm, freshly washed blanket in good condition.", "Eastleigh", settled),
        ("Mercy", "Maternity tops, size M", "Maternity wear", "Gently used", "Two comfortable tops with room to grow.", "Westlands", settled),
        ("Halima", "Manual feeding bottles", "Feeding", "New", "Two unused bottles still in their packaging.", "Parklands", settled),
        ("Wanjiru", "Baby bath and care set", "Baby care", "Gently used", "Clean bath support and a small storage caddy.", "Ngara", settled),
        ("Achieng", "Handmade newborn booties", "Baby clothes", "New", "A pair of soft booties, knitted this week.", "Kilimani", now_iso())
    ]
    if db.execute("SELECT COUNT(*) FROM resources").fetchone()[0] == 0:
        db.executemany(
            """INSERT INTO resources
            (owner_name, title, category, condition, description, location, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            resources
        )
