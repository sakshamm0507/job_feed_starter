"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
ROOT = Path(__file__).resolve().parent.parent

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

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

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            " ".join(j["company"].split()).casefold(),
            " ".join(j["title"].split()).casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    freshers = [job for job in jobs if is_fresher(job)]
    return [dict(job, city=normalize_city(job["city"])) for job in dedupe(freshers)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, returning newest posts first."""
    filtered = (
        fresher_feed(jobs)
        if fresher_only
        else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    )
    if city:
        normalized_city = normalize_city(city).casefold()
        filtered = [job for job in filtered if job["city"].casefold() == normalized_city]
    if role_contains:
        query = role_contains.casefold()
        filtered = [job for job in filtered if query in job["title"].casefold()]
    return sorted(filtered, key=lambda job: job.get("posted_on", ""), reverse=True)

class JobFeedHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            return super().do_GET()
        params = parse_qs(parsed.query)
        jobs = search(
            load(ROOT / "data" / "jobs.json"),
            city=params.get("city", [None])[0],
            role_contains=params.get("q", [None])[0],
        )
        body = json.dumps(jobs).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Serving job feed at http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), JobFeedHandler).serve_forever()
