from fastapi.testclient import TestClient

from main import app


def test_shortening_redirect_stats_and_persistence(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "shorturl.db"))

    with TestClient(app) as client:
        created = client.post("/shorten", json={"url": "https://example.com/a-long-path"})
        assert created.status_code == 201
        body = created.json()
        short_id = body["short_id"]
        assert body["short_url"].endswith(f"/{short_id}")

        redirected = client.get(f"/{short_id}", follow_redirects=False)
        assert redirected.status_code == 307
        assert redirected.headers["location"] == "https://example.com/a-long-path"

    # Restart the application lifespan: the existing SQLite record can still be read.
    with TestClient(app) as restarted_client:
        stats = restarted_client.get(f"/stats/{short_id}")
        assert stats.status_code == 200
        assert stats.json()["full_url"] == "https://example.com/a-long-path"
        assert stats.json()["redirect_count"] == 1
