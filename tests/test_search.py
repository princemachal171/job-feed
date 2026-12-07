import json, threading, urllib.error, urllib.request
from http.server import HTTPServer
from jobfeed.feed import load, normalize_city, search

JOBS = [
    {"id": "1", "company": "Acme", "title": "Data Analyst", "city": "pune", "experience": "Fresher", "posted_on": "2026-11-01", "url": "https://x/1"},
    {"id": "2", "company": "Acme", "title": "Senior Analyst", "city": "PUNE", "experience": "5+ years", "posted_on": "2026-11-05", "url": "https://x/2"},
    {"id": "3", "company": "Kite", "title": "Business Analyst", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-09", "url": "https://x/3"},
    {"id": "4", "company": "Kite", "title": "Sales Executive", "city": "Bangalore", "experience": "Fresher", "posted_on": "2026-11-20", "url": "https://x/4"},
    {"id": "5", "company": "Kite", "title": "BUSINESS ANALYST", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-09", "url": "https://x/3?utm_source=feed"},
]

def ids(jobs):
    return [j["id"] for j in jobs]

def test_search_city_and_role_ignore_case_newest_first():
    assert ids(search(JOBS, city="pune", role_contains="ANALYST")) == ["3", "1"]

def test_search_can_include_non_freshers():
    assert ids(search(JOBS, city="Pune", role_contains="analyst", fresher_only=False)) == ["3", "2", "1"]

def test_search_without_filters_and_city_alias():
    assert ids(search(JOBS)) == ["4", "3", "1"]
    assert ids(search(JOBS, city="bengaluru")) == ["4"]
    assert search(JOBS)[0]["city"] == "Bengaluru"

def test_old_and_new_city_names_are_the_same_city():
    jobs = load()
    for old, new in [("Bangalore", "Bengaluru"), ("Gurgaon", "Gurugram"), ("Delhi", "New Delhi"), ("Navi Mumbai", "Mumbai")]:
        assert normalize_city(old) == normalize_city(new) == normalize_city(new.upper()) == new
        assert search(jobs, city=new) == search(jobs, city=old.lower()) != []

def test_get_jobs_endpoint():
    from api.jobs import handler
    server = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        jobs = json.load(urllib.request.urlopen(base + "/jobs?city=pune&q=ANALYST"))
        assert jobs and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in jobs)
        assert [j["posted_on"] for j in jobs] == sorted((j["posted_on"] for j in jobs), reverse=True)

        # pagination: optional limit/offset, total count in a header
        everything = json.load(urllib.request.urlopen(base + "/jobs"))
        r = urllib.request.urlopen(base + "/jobs?limit=5&offset=5")
        assert json.load(r) == everything[5:10]
        assert r.headers["X-Total-Count"] == str(len(everything))
        assert json.load(urllib.request.urlopen(base + "/jobs?offset=200")) == everything[200:]
        for bad in ("limit=abc", "limit=0", "offset=-1"):
            try:
                urllib.request.urlopen(base + "/jobs?" + bad)
                assert False, bad + " should be rejected"
            except urllib.error.HTTPError as e:
                assert e.code == 400
    finally:
        server.shutdown()
