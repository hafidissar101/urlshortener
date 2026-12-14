import os

os.environ["DATABASE_URL"] = "sqlite:///test.db"

from app import create_app  # noqa: E402

client = create_app().test_client()


def test_health():
    assert client.get("/health").status_code == 200


def test_shorten_and_follow():
    res = client.post("/shorten", data={"url": "https://example.com"})
    code = res.text.split('href="http://localhost/')[1].split('"')[0]
    assert client.get("/" + code).location == "https://example.com"


def test_rejects_bad_link():
    assert client.post("/shorten", data={"url": "javascript:alert(1)"}).status_code == 400
