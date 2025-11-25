from fastapi.testclient import TestClient

from src.server import app, store

client = TestClient(app)


def test_homepage_renders():
    response = client.get("/")
    assert response.status_code == 200
    assert "EcoSmart Assistant" in response.text


def test_chat_endpoint_returns_thread_partial():
    headers = {"HX-Request": "true"}
    response = client.post("/chat", data={"message": "I drive 10 miles"}, headers=headers)
    assert response.status_code == 200
    body = response.text.lower()
    assert "message user" in body
    assert "message agent" in body
    client.post("/reset", headers=headers)
