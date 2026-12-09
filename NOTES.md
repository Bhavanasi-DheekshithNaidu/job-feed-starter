# Notes

- **What broke:** `normalize_city` did a case-sensitive lookup in `CITY_ALIASES`; `min_years` returned `nums[-1]` (the max) instead of the minimum; `dedupe` used raw case-sensitive `(company, title, city)` keys.
- **What changed:** Lowercased/stripped inputs in `normalize_city` and `dedupe` (also normalizing city aliases in `dedupe`), and changed `min_years` to `min(int(n) for n in nums)`.
- **Backend track:** Added `search(jobs, city=None, role_contains=None, fresher_only=True)` to `jobfeed/feed.py` (sorted newest first by `posted_on`) and exposed `GET /jobs` via FastAPI in `app.py`.
- **Threw away:** Nothing from the existing API; kept all original function names intact for hidden tests.
