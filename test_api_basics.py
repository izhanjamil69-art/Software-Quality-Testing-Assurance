import csv
import os
from pathlib import Path
import time
import pytest
import requests

BASE_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
MAX_SECONDS = 2.0
HERE = Path(__file__).parent

with open(HERE / "api_data.csv", newline="", encoding="utf-8") as f:
    POST_ROWS = list(csv.DictReader(f))

@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        r = requests.request(method, BASE_URL + path, timeout=10, **kwargs)
        return r, time.perf_counter() - start
    return _call

@pytest.mark.parametrize("row", POST_ROWS, ids=[r["test_id"] for r in POST_ROWS])
def test_post_id_boundaries(call, row):
    r, secs = call("GET", f"/posts/{row['post_id']}")
    assert secs < MAX_SECONDS, f"Response too slow: {secs:.2f}s"
    assert r.status_code == int(row["expected_status"]), (
        f"Expected {row['expected_status']} for post_id={row['post_id']}, got {r.status_code}" 
    ) 
    print(f" -> Asserted post_id == {row['post_id']}, status == {r.status_code}, time  == {secs:.2f}s") 
