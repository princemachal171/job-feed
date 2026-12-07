# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
See `ISSUE.md` for the task and `NOTES.md` for what was fixed.

```bash
pip install pytest && pytest -q        # 8 tests
python api/jobs.py                     # http://localhost:8000/jobs?city=Pune&q=analyst
```

`GET /jobs?city=<city>&q=<text in title>` returns a JSON list of fresher posts, newest first. Both params are optional and case-insensitive, and city aliases work (`bangalore` → `Bengaluru`).
