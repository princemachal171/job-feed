# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
See `ISSUE.md` for the task and `NOTES.md` for what was fixed.

```bash
pip install pytest && pytest -q            # 9 tests
python api/jobs.py                         # API: http://localhost:8000/jobs?city=Pune&q=analyst
python -m jobfeed.feed > docs/feed.json    # rebuild the page's data after changing feed.py
python -m http.server 8080 -d docs         # page: http://localhost:8080
```

`GET /jobs?city=<city>&q=<text in title>` returns a JSON list of fresher posts, newest first. Both params are optional and case-insensitive, and city aliases work (`bangalore` → `Bengaluru`).
Optional paging: `&limit=20&offset=0`. The total is in the `X-Total-Count` response header.

Live API (Vercel): https://job-feed-amber.vercel.app/jobs?city=Pune&q=analyst
Page (GitHub Pages, from `docs/`): https://princemachal171.github.io/job-feed/
