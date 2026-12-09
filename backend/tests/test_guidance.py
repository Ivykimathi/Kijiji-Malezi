import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException

from app import database
from app.modules.accounts import service as accounts
from app.modules.guidance import service as guidance
from app.modules.guidance.content import ARTICLES, DISCLAIMER
from app.modules.resource_exchange import service as resources


class GuidanceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.path_patcher = patch.object(database, "DB_PATH", Path(self.temp_dir.name) / "test.sqlite3")
        self.path_patcher.start()
        database.init_db()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_library_names_a_source_and_does_not_diagnose_danger_signs(self):
        library = guidance.library()
        self.assertIn("not a diagnosis", library["disclaimer"])
        self.assertTrue(library["articles"])
        for article in ARTICLES:
            self.assertTrue(article["source_name"])
            self.assertEqual(len(article["reviewed_on"]), 10)
        danger = next(item for item in library["articles"] if item["id"] == "danger-signs")
        self.assertIn("seek medical attention", danger["body"].lower())
        self.assertIn("do not diagnose", danger["body"].lower())
        self.assertIn(DISCLAIMER, library["disclaimer"])

    def test_every_topic_and_age_has_a_sourced_note(self):
        ages = [item["id"] for item in guidance.library()["ages"] if item["id"] != "all"]
        for topic in ("prepare", "general_care", "feeding", "danger_signs"):
            for age in ages:
                found = guidance.library(topic, age)["articles"]
                self.assertTrue(found, f"{topic} at {age} is empty")
                for article in found:
                    self.assertTrue(article["source_name"])
                    self.assertIn("reviewed_on", article)
        for age in ages:
            neonate = guidance.library("neonate", age)
            topics = {article["topic"] for article in neonate["articles"]}
            self.assertTrue({"general_care", "feeding", "danger_signs"} <= topics, age)
            self.assertTrue(neonate["articles"] or neonate["vaccination_visits"])
            self.assertTrue(
                any(article["topic"] == "vaccines" for article in neonate["articles"])
                or neonate["vaccination_visits"],
                f"neonate vaccines at {age}",
            )

    def test_a_father_can_join_before_the_baby_is_born(self):
        joined = accounts.register(
            "Otieno",
            "otieno@malezi.test",
            "welcome123",
            "Pregnancy",
            "First baby",
            "free",
            "dad",
            "expecting",
            (date.today() + timedelta(days=40)).isoformat(),
            ""
        )
        user = joined["user"]
        self.assertEqual(user["parent_role"], "dad")
        self.assertEqual(user["child_status"], "expecting")
        self.assertEqual(user["stage"], "Pregnancy")
        self.assertEqual(user["child_born_on"], "")
        plan = guidance.child_plan(user)
        self.assertFalse(plan["has_birth_date"])
        self.assertEqual(plan["vaccinations"], [])

    def test_birth_date_predicts_the_clinic_dates_and_a_passed_milestone(self):
        born = (date.today() - timedelta(days=42)).isoformat()
        joined = accounts.register(
            "Achieng",
            "achieng@malezi.test",
            "welcome123",
            "Newborn",
            "",
            "free",
            "mom",
            "born",
            "",
            born
        )
        plan = guidance.child_plan(joined["user"])
        self.assertTrue(plan["has_birth_date"])
        by_id = {item["id"]: item for item in plan["vaccinations"]}
        self.assertEqual(by_id["birth"]["status"], "date_passed")
        self.assertIn("clinic card", by_id["birth"]["advice"])
        self.assertEqual(by_id["week-6"]["status"], "due_now")
        self.assertIn("BCG", by_id["birth"]["vaccines"][0])
        smile = next(item for item in plan["milestones"] if item["id"] == "notices-you")
        self.assertEqual(smile["status"], "window_passed")
        self.assertIn("not a diagnosis", smile["advice"].lower())
        social = next(item for item in plan["milestones"] if item["id"] == "social-smile")
        self.assertEqual(social["status"], "open")

    def test_a_listing_can_be_a_gift_or_a_throwaway_price(self):
        gift = resources.create_resource(
            "Njeri", "Cotton wraps", "Baby clothes", "Gently used", "Three clean wraps.", "Kilimani"
        )
        self.assertEqual(gift["offer_type"], "donate")
        self.assertEqual(gift["price_kes"], 0)
        sale = resources.create_resource(
            "Njeri", "Spare bottles", "Feeding", "Gently used", "Two clean bottles.", "Kilimani", "sell", 400
        )
        self.assertEqual(sale["price_kes"], 400)
        with self.assertRaises(HTTPException) as error:
            resources.create_resource(
                "Njeri", "Spare bowls", "Feeding", "Gently used", "Two clean bowls.", "Kilimani", "sell", 0
            )
        self.assertEqual(error.exception.status_code, 400)

    def test_bolt_send_is_recorded_and_the_recipient_pays(self):
        listing = resources.create_resource(
            "Njeri", "Cotton wraps", "Baby clothes", "Gently used", "Three clean wraps.", "Kilimani"
        )
        request = resources.create_request(listing["id"], "Amina", "I can use these.")
        resources.update_request_status(request["id"], "Njeri", "accepted")
        with self.assertRaises(HTTPException):
            resources.update_request_status(request["id"], "Amina", "collecting", "Hi", "bolt_send")
        planned = resources.update_request_status(
            request["id"], "Amina", "collecting", "Westlands stage, Saturday noon", "bolt_send"
        )
        self.assertEqual(planned["delivery_method"], "bolt_send")
        self.assertIn("Westlands", planned["handover_note"])
