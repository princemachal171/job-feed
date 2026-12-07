import json
from pathlib import Path
from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parent.parent

def test_frontend_feed_json_is_up_to_date():
    # if this fails, regenerate: python -m jobfeed.feed > docs/feed.json
    assert json.loads((ROOT / "docs" / "feed.json").read_text()) == search(load(ROOT / "data" / "jobs.json"))
