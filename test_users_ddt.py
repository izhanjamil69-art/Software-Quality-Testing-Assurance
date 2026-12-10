import csv
import os
import time
from pathlib import Path
import pytest
import requests

BASE_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
MAX_SECONDS = 2.0
CSV_PATH = Path(__file__).parent / "users_data.csv"


@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        r = requests.request(method, BASE_URL + path, timeout=10, **kwargs)
        return r, time.perf_counter() - start

    return _call


def load_users_csv(path: Path):
    with path.open(mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


ROWS = load_users_csv(CSV_PATH)


@pytest.mark.parametrize("row", ROWS, ids=[r["test_id"] for r in ROWS])
def test_user_id_boundaries(call, row):
    user_id = row["user_id"]
    expected_status = int(row["expected_status"])

    r, secs = call("GET", f"/users/{user_id}")

    assert r.status_code == expected_status
    assert secs < MAX_SECONDS
    if expected_status == 200:
        data = r.json()
        assert data["id"] == int(user_id)