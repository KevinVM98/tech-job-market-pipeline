import pytest
import requests

from ingestion.clients.remoteok import RemoteOKClientError, fetch_remoteok_jobs


class FakeResponse:
    def __init__(self, payload, status_error=None):
        self.payload = payload
        self.status_error = status_error

    def raise_for_status(self):
        if self.status_error:
            raise self.status_error

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, payload, status_error=None):
        self.payload = payload
        self.status_error = status_error

    def get(self, url, headers, timeout):
        return FakeResponse(self.payload, self.status_error)


def test_fetch_remoteok_jobs_filters_metadata_and_returns_jobs():
    payload = [
        {
            "last_updated": 123456,
            "legal": "Please link back to RemoteOK.",
        },
        {
            "id": "job_1",
            "position": "Data Engineer",
            "company": "Example Company",
        },
        {
            "id": "job_2",
            "position": "Analytics Engineer",
            "company": "Another Company",
        },
    ]

    result = fetch_remoteok_jobs(session=FakeSession(payload))

    assert result["source"] == "remoteok"
    assert result["records_count"] == 2
    assert result["metadata"]["last_updated"] == 123456
    assert result["records"][0]["position"] == "Data Engineer"


def test_fetch_remoteok_jobs_rejects_non_list_payload():
    payload = {"unexpected": "object"}

    with pytest.raises(RemoteOKClientError):
        fetch_remoteok_jobs(session=FakeSession(payload))


def test_fetch_remoteok_jobs_raises_on_request_error():
    error = requests.HTTPError("500 Server Error")

    with pytest.raises(RemoteOKClientError):
        fetch_remoteok_jobs(session=FakeSession(payload=[], status_error=error))