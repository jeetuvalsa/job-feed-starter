# Notes

- **What broke:**
  1. `normalize_city()` looked up `CITY_ALIASES` without lowercasing the input, so `"Bangalore"` missed `"bangalore"`.
  2. `min_years()` picked `nums[-1]` (highest number) instead of the minimum, misclassifying `"0-2 yrs"` as 2 and `"1-3 years"` as 3.
  3. `dedupe()` compared raw `(company, title, city)` strings, failing on case differences and city aliases.
- **What I changed:**
  - Fixed `normalize_city()`, `min_years()`, and `dedupe()` in `jobfeed/feed.py` (with UTF-8 in `load()`), and added `search(jobs, city=None, role_contains=None, fresher_only=True)` sorted newest first.
  - Added `app.py` (`http.server`) serving `GET /jobs` and static files, plus mobile-first `index.html` reading `data/jobs.json` with city filter & search box.
- **What I threw away / skipped:** Skipped external web frameworks/bundlers to keep zero dependencies.
