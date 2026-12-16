"""Structural checks for the news automation workflows."""
import pathlib
import re

WORKFLOWS = pathlib.Path(__file__).resolve().parents[1] / ".github" / "workflows"
WRITERS = ("add-news.yml", "scrape.yml", "sync-releases.yml")


def test_bots_share_one_concurrency_group():
    """Los tres workflows que hacen push a main no deben pisarse entre sí."""
    for name in WRITERS:
        text = (WORKFLOWS / name).read_text(encoding="utf-8")
        assert re.search(
            r"^concurrency:\n  group: cianova-news\n  cancel-in-progress: false",
            text,
            re.MULTILINE,
        ), name


def test_scrape_workflow_refreshes_recent_documents():
    text = (WORKFLOWS / "scrape.yml").read_text(encoding="utf-8")
    assert "python scripts/scrape_minecraft.py --limit 10" in text


def test_validate_checks_index_is_up_to_date():
    text = (WORKFLOWS / "validate.yml").read_text(encoding="utf-8")
    assert "python scripts/build_index.py --check" in text
