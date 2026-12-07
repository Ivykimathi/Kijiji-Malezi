"""Business rule: health content goes live only with a source and a professional review."""
from ..exceptions import ContentNotReadyToPublish


def _missing_details(content):
    required = {
        "source name": content.source_name,
        "reviewer": content.reviewed_by,
        "review date": content.reviewed_on,
    }
    return [label for label, value in required.items() if not value]


def publish(content):
    missing = _missing_details(content)
    if missing:
        raise ContentNotReadyToPublish(f"Cannot publish. Missing: {', '.join(missing)}.")
    content.is_published = True
    content.save(update_fields=["is_published", "updated_at"])
    return content


def unpublish(content):
    content.is_published = False
    content.save(update_fields=["is_published", "updated_at"])
    return content
