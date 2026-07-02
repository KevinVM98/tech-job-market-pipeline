from __future__ import annotations

from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ARBEITNOW_API_URL = "https://www.arbeitnow.com/api/job-board-api"

DEFAULT_HEADERS = {
    "Accept": "application/json",
    "User-Agent": "tech-job-market-pipeline/0.1",
}


class ArbeitnowClientError(RuntimeError):
    """Raised when the Arbeitnow client fails to fetch or validate data."""


def build_session() -> requests.Session:
    """Create a requests session with retry behavior."""

    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session


def fetch_arbeitnow_jobs(
    session: requests.Session | None = None,
    timeout: int = 30,
    max_pages: int = 3,
) -> dict[str, Any]:
    """
    Fetch raw jobs from Arbeitnow.

    Arbeitnow returns a paginated response with:
    - data: list of job postings
    - links: pagination links
    - meta: pagination metadata

    max_pages is intentionally limited for the first version so local runs stay fast.
    """

    http = session or build_session()

    all_jobs: list[dict[str, Any]] = []
    page = 1
    pages_fetched = 0
    latest_meta: dict[str, Any] = {}

    while page <= max_pages:
        try:
            response = http.get(
                ARBEITNOW_API_URL,
                headers=DEFAULT_HEADERS,
                params={"page": page},
                timeout=timeout,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ArbeitnowClientError(f"Failed to fetch Arbeitnow jobs: {exc}") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise ArbeitnowClientError("Arbeitnow response was not valid JSON.") from exc

        if not isinstance(payload, dict):
            raise ArbeitnowClientError(
                f"Unexpected Arbeitnow payload type: {type(payload).__name__}"
            )

        jobs = payload.get("data", [])

        if not isinstance(jobs, list):
            raise ArbeitnowClientError("Unexpected Arbeitnow 'data' field type.")

        for job in jobs:
            if isinstance(job, dict):
                all_jobs.append(job)

        latest_meta = payload.get("meta", {})
        pages_fetched += 1

        links = payload.get("links", {})
        next_url = links.get("next") if isinstance(links, dict) else None

        if not next_url:
            break

        page += 1

    return {
        "source": "arbeitnow",
        "metadata": {
            "pages_fetched": pages_fetched,
            "latest_meta": latest_meta,
        },
        "records_count": len(all_jobs),
        "records": all_jobs,
    }


if __name__ == "__main__":
    result = fetch_arbeitnow_jobs()
    print(f"Fetched {result['records_count']} Arbeitnow jobs.")