"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    # CHANGED: Previously `c = city.strip()` (case-sensitive, so "Bangalore" missed CITY_ALIASES).
    # Now lowercased before lookup so aliases match regardless of case.
    c = city.strip().lower()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # CHANGED: Previously `return int(nums[-1]) if nums else None` (picked the max, e.g., 2 in "0-2 yrs").
    # Now takes the minimum number so fresher ranges like "0-2 yrs" and "1-3 years" are included.
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        # CHANGED: Previously `k = (j["company"], j["title"], j["city"])` (case-sensitive).
        # Now strips/lowercases company, title, and normalized city so case/alias duplicates are caught.
        k = (j["company"].strip().lower(), j["title"].strip().lower(), normalize_city(j["city"]).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

# NEWLY ADDED (Backend track): Search and filter deduplicated jobs, sorted newest first by posted_on.
def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter deduplicated jobs by fresher status, city, and role, sorted newest first."""
    results = []
    target_city = normalize_city(city).lower() if city and city.strip() else None
    target_role = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        norm_city = normalize_city(j["city"])
        if target_city and norm_city.lower() != target_city:
            continue
        if target_role and target_role not in j["title"].lower():
            continue
        results.append(dict(j, city=norm_city))

    results.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return results
