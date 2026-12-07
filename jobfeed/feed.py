"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid"}  # plus anything starting with utm_

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def clean_url(url):
    """Same link = same URL once tracking params (utm_*, gclid, fbclid) and host case are ignored."""
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(q), ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring case and tracking params."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(),
             normalize_city(j["city"]), clean_url(j.get("url", "")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean feed filtered by city (aliases ok) and a title substring, both case-insensitive. Newest first."""
    out = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        out = [j for j in out if j["city"] == normalize_city(city)]
    if role_contains and role_contains.strip():
        q = role_contains.strip().casefold()
        out = [j for j in out if q in j["title"].casefold()]
    return sorted(out, key=lambda j: j["posted_on"], reverse=True)  # ISO dates sort as strings

if __name__ == "__main__":  # data for the frontend page: python -m jobfeed.feed > docs/feed.json
    print(json.dumps(search(load()), indent=1))
