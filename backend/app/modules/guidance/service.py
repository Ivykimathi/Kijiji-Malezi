"""Predict clinic dates and milestone windows from a birth date. The clinic card remains the record."""
import calendar
from datetime import date, timedelta

from .content import (
    AGES,
    ARTICLES,
    DISCLAIMER,
    LATE_VISIT_ADVICE,
    MILESTONE_PASSED_ADVICE,
    MILESTONES,
    NEONATE_TOPIC_IDS,
    SCHEDULE_FOOTNOTE,
    TOPICS,
    VACCINATION_VISITS,
)


def _matches_age(item: dict, age: str) -> bool:
    if not age or age == "all":
        return True
    groups = item.get("age_groups")
    if groups is None:
        group = item.get("age_group")
        groups = [group] if group else []
    return age in groups or "all" in groups


def library(topic: str = "", age: str = "") -> dict:
    articles = list(ARTICLES)
    if topic == "neonate":
        articles = [item for item in articles if item["topic"] in NEONATE_TOPIC_IDS]
    elif topic:
        articles = [item for item in articles if item["topic"] == topic]
    if age and age != "all":
        articles = [item for item in articles if _matches_age(item, age)]
    visits = [
        {key: value for key, value in visit.items() if key != "shift"}
        for visit in VACCINATION_VISITS
        if _matches_age(visit, age)
    ]
    if topic and topic not in {"neonate", "vaccines"}:
        visits = []
    return {
        "disclaimer": DISCLAIMER,
        "topics": TOPICS,
        "ages": AGES,
        "articles": articles,
        "vaccination_visits": visits,
        "schedule_footnote": SCHEDULE_FOOTNOTE,
    }


def child_plan(user, today: date | None = None) -> dict:
    today = today or date.today()
    born_on = (user.get("child_born_on") or "").strip()
    payload = {
        "disclaimer": DISCLAIMER,
        "has_birth_date": bool(born_on),
        "child_status": user.get("child_status") or "",
        "due_on": user.get("due_on") or "",
        "child_born_on": born_on,
        "age_label": "",
        "vaccinations": [],
        "milestones": [],
        "schedule_footnote": SCHEDULE_FOOTNOTE,
    }
    if not born_on:
        return payload
    born = date.fromisoformat(born_on)
    age_days = (today - born).days
    payload["age_label"] = _age_label(age_days)
    payload["vaccinations"] = [_visit_for(born, visit, today) for visit in VACCINATION_VISITS]
    payload["milestones"] = [_milestone_for(born, item, today) for item in MILESTONES]
    return payload


def _visit_for(born: date, visit: dict, today: date) -> dict:
    due = _shift(born, visit["shift"])
    delta = (today - due).days
    if delta < 0:
        status = "upcoming"
        status_label = "Coming up"
        advice = ""
    elif delta <= 14:
        status = "due_now"
        status_label = "Due around now"
        advice = "Take the clinic card to the child welfare clinic if this dose is not already written on it."
    else:
        status = "date_passed"
        status_label = "Predicted date has passed"
        advice = LATE_VISIT_ADVICE
    shown = {key: value for key, value in visit.items() if key != "shift"}
    shown.update({
        "due_on": due.isoformat(),
        "status": status,
        "status_label": status_label,
        "advice": advice,
    })
    return shown


def _milestone_for(born: date, item: dict, today: date) -> dict:
    start = born + timedelta(days=item["start_days"])
    end = born + timedelta(days=item["end_days"])
    if today < start:
        status = "upcoming"
        status_label = "Coming up"
        advice = ""
    elif today <= end:
        status = "open"
        status_label = "In this window"
        advice = "This is a window many babies show this. It is not a test to pass."
    else:
        status = "window_passed"
        status_label = "Window has passed"
        advice = MILESTONE_PASSED_ADVICE
    return {
        "id": item["id"],
        "title": item["title"],
        "age_label": item["age_label"],
        "what_to_notice": item["what_to_notice"],
        "window_starts_on": start.isoformat(),
        "window_ends_on": end.isoformat(),
        "status": status,
        "status_label": status_label,
        "advice": advice,
        "source_name": item["source_name"],
        "source_url": item["source_url"],
        "reviewed_on": item["reviewed_on"],
        "review_note": item["review_note"],
    }


def _shift(born: date, shift: tuple) -> date:
    kind, amount = shift
    if kind == "days":
        return born + timedelta(days=amount)
    month_index = born.month - 1 + amount
    year = born.year + month_index // 12
    month = month_index % 12 + 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(born.day, last))


def _age_label(days: int) -> str:
    if days < 0:
        return "Birth date is ahead of today"
    if days < 14:
        return "1 day old" if days == 1 else f"{days} days old"
    weeks = days // 7
    if weeks < 16:
        return "1 week old" if weeks == 1 else f"{weeks} weeks old"
    months = days // 30
    return "about 1 month old" if months == 1 else f"about {months} months old"
