import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app import database
from app.modules.circles import service as circles
from app.modules.circles.schemas import CreateCircleInput, CreateEventInput
from app.modules.resource_exchange import service as resources
from fastapi import HTTPException


class ModuleServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patcher = patch.object(database, "DB_PATH", self.db_path)
        self.path_patcher.start()
        database.init_db()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_circle_post_and_comment_are_returned_together(self):
        first_join = circles.join_circle("expecting-mothers", "Amina")
        repeated_join = circles.join_circle("expecting-mothers", "Amina")
        self.assertEqual(first_join["circle_id"], repeated_join["circle_id"])
        self.assertEqual(circles.list_circles()[0]["member_count"], 1)

        post = circles.create_post(
            "expecting-mothers",
            "Amina",
            "A small question",
            "What should I bring to my first visit?"
        )
        comment = circles.add_comment(post["id"], "Njeri", "Writing down questions helped me.")

        self.assertEqual(comment["post_id"], post["id"])
        posts = circles.list_posts("expecting-mothers")
        self.assertEqual(posts[0]["title"], "A small question")
        self.assertEqual(posts[0]["comments"][0]["author_name"], "Njeri")

    def test_created_circle_includes_its_creator_as_a_member(self):
        created = circles.create_circle(
            "Amina",
            "Fathers and Partners",
            "Fathers & partners",
            "A welcoming group for fathers and partners.",
            "Fathers and caregivers are welcome here."
        )

        self.assertEqual(created["member_count"], 1)
        self.assertEqual(circles.join_circle(created["id"], "Amina")["circle_id"], created["id"])
        self.assertEqual(next(item for item in circles.list_circles() if item["id"] == created["id"])["member_count"], 1)

    def test_post_report_can_be_reviewed_and_hidden(self):
        post_id = circles.list_posts("expecting-mothers")[0]["id"]
        report = circles.report_content("post", post_id, "Amina", "unsafe_advice", "This needs review.")

        self.assertEqual(circles.list_moderation_reports()[0]["content_title"], "What helped you feel ready for your first visit?")
        with self.assertRaises(HTTPException) as duplicate:
            circles.report_content("post", post_id, "amina", "unsafe_advice", "Another report.")
        self.assertEqual(duplicate.exception.status_code, 409)

        resolved = circles.resolve_report(report["id"], "Moderator", "hide")
        self.assertEqual(resolved["status"], "reviewed")
        self.assertEqual(circles.list_posts("expecting-mothers"), [])
        self.assertEqual(circles.list_moderation_reports(), [])

    def test_comment_report_can_be_dismissed_without_hiding_content(self):
        comment_id = circles.list_posts("expecting-mothers")[0]["comments"][0]["id"]
        report = circles.report_content("comment", comment_id, "Amina", "other", "")

        resolved = circles.resolve_report(report["id"], "Moderator", "dismiss")

        self.assertEqual(resolved["status"], "dismissed")
        self.assertEqual(len(circles.list_posts("expecting-mothers")[0]["comments"]), 1)

    def test_post_type_is_persisted(self):
        post = circles.create_post(
            "expecting-mothers",
            "Amina",
            "A question for the circle",
            "What helped you prepare for your first visit?",
            "question"
        )

        self.assertEqual(post["post_type"], "question")
        self.assertEqual(circles.list_posts("expecting-mothers")[0]["post_type"], "question")

    def test_event_creation_and_rsvp_are_persisted_idempotently(self):
        event = circles.create_event(
            "expecting-mothers",
            "Amina",
            "A circle check-in",
            "A relaxed online chat.",
            datetime.now(timezone.utc) + timedelta(days=3),
            "Online",
            "Online community room"
        )

        circles.rsvp_to_event(event["id"], "Njeri")
        repeated_rsvp = circles.rsvp_to_event(event["id"], "njeri")
        listed_event = next(
            item for item in circles.list_events("expecting-mothers", "Njeri")
            if item["id"] == event["id"]
        )

        self.assertEqual(repeated_rsvp["rsvp_count"], 1)
        self.assertTrue(listed_event["is_attending"])
        self.assertEqual(listed_event["rsvp_count"], 1)

    def test_event_requires_a_timezone_aware_future_time(self):
        with self.assertRaises(ValueError):
            CreateEventInput(
                host_name="Amina",
                title="A circle check-in",
                starts_at=datetime.now() + timedelta(days=1),
                event_format="Online",
                location="Online community room"
            )

        with self.assertRaises(HTTPException) as error:
            circles.create_event(
                "expecting-mothers",
                "Amina",
                "A circle check-in",
                "",
                datetime.now(timezone.utc) - timedelta(days=1),
                "Online",
                "Online community room"
            )
        self.assertEqual(error.exception.status_code, 400)

    def test_resource_request_requires_owner_acceptance_before_completion(self):
        listing = resources.create_resource(
            "Njeri",
            "Cotton wraps",
            "Baby clothes",
            "Gently used",
            "Three clean wraps.",
            "Kilimani"
        )
        request = resources.create_request(listing["id"], "Amina", "I can collect this week.")
        self.assertEqual(resources.list_requests("Njeri")[0]["viewer_role"], "owner")
        self.assertEqual(resources.list_requests("Amina")[0]["viewer_role"], "requester")

        with self.assertRaises(HTTPException) as error:
            resources.update_request_status(request["id"], "Amina", "completed")
        self.assertEqual(error.exception.status_code, 409)

        resources.update_request_status(request["id"], "Njeri", "accepted")
        completed = resources.update_request_status(request["id"], "Amina", "completed")
        self.assertEqual(completed["status"], "completed")
        self.assertEqual(resources.list_resources()[0]["status"], "exchanged")

    def test_one_listing_is_held_for_a_single_request_until_it_is_freed(self):
        listing = resources.create_resource(
            "Njeri", "Cotton wraps", "Baby clothes", "Gently used", "Three clean wraps.", "Kilimani"
        )
        resources.create_request(listing["id"], "Amina", "I can collect this week.")
        with self.assertRaises(HTTPException) as blocked:
            resources.create_request(listing["id"], "Achieng", "I need these too.")
        self.assertEqual(blocked.exception.status_code, 409)

        pending = resources.list_requests("Njeri")[0]
        resources.update_request_status(pending["id"], "Njeri", "rejected")
        self.assertEqual(
            next(item["status"] for item in resources.list_resources() if item["id"] == listing["id"]),
            "available"
        )
        second = resources.create_request(listing["id"], "Achieng", "Still hoping.")
        resources.update_request_status(second["id"], "Njeri", "accepted")
        arranged = resources.update_request_status(second["id"], "Achieng", "collecting", "Saturday at the mall, noon.")
        self.assertEqual(arranged["status"], "collecting")
        self.assertEqual(arranged["handover_note"], "Saturday at the mall, noon.")

    def test_member_cannot_request_own_listing(self):
        listing = resources.create_resource(
            "Amina",
            "Baby blanket",
            "Blankets",
            "New",
            "Soft cotton blanket, unused.",
            "Kilimani"
        )
        with self.assertRaises(HTTPException) as error:
            resources.create_request(listing["id"], "Amina", "")
        self.assertEqual(error.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
