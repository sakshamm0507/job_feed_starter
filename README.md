# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed. The mobile-first page is available at `/`, and the JSON API is available at `/jobs`.

## Run locally

From the project directory, start the standard-library HTTP server:

```sh
python -m jobfeed.feed
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Filter API results with `/jobs?city=Pune&q=analyst`; `q` searches job titles. The API returns fresher jobs sorted newest first.

Run the tests with `pip install pytest && pytest -q`.
