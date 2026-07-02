from __future__ import annotations

from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

REMOTEOK_API_URL = "https://remoteok.com/api"

DEFAULT_HEADERS = {
    "Accept": "application/json",
    "User-Agent": "tech-job-market-pipeline/0.1",
}


class RemoteOKClientError(RuntimeError):
    """Raised when the RemoteOK client fails to fetch or validate data."""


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


def fetch_remoteok_jobs(
    session: requests.Session | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    """
    Fetch raw jobs from RemoteOK.

    RemoteOK returns a list where the first object usually contains metadata/legal info.
    The actual job postings are the objects that contain an 'id' field.
    """

    http = session or build_session()

    try:
        response = http.get(
            REMOTEOK_API_URL,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RemoteOKClientError(f"Failed to fetch RemoteOK jobs: {exc}") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise RemoteOKClientError("RemoteOK response was not valid JSON.") from exc

    if not isinstance(payload, list):
        raise RemoteOKClientError(
            f"Unexpected RemoteOK payload type: {type(payload).__name__}"
        )

    metadata: dict[str, Any] = {}
    jobs: list[dict[str, Any]] = []

    for item in payload:
        if not isinstance(item, dict):
            continue

        if "id" in item:
            jobs.append(item)
        else:
            metadata.update(item)

    return {
        "source": "remoteok",
        "metadata": metadata,
        "records_count": len(jobs),
        "records": jobs,
    }


if __name__ == "__main__":
    result = fetch_remoteok_jobs()
    print(f"Fetched {result['records_count']} RemoteOK jobs.")