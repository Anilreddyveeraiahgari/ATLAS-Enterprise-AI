
import secrets

from fastapi.testclient import TestClient

from app.main import app


def main():
    client_a = TestClient(app)
    client_b = TestClient(app)

    unique_word = "orion" + secrets.token_hex(5)
    content = (
        f"Project {unique_word} has a testing budget "
        "of 4500 dollars."
    )

    response = client_a.get("/api/guest/session")
    assert response.status_code == 200, response.text

    response = client_b.get("/api/guest/session")
    assert response.status_code == 200, response.text

    upload = client_a.post(
        "/api/guest/upload",
        files={
            "file": (
                "test_document.txt",
                content.encode("utf-8"),
                "text/plain",
            )
        },
    )
    assert upload.status_code == 200, upload.text
    assert upload.json()["status"] == "uploaded"

    documents = client_a.get("/api/guest/documents")
    assert documents.status_code == 200, documents.text

    uploaded = documents.json()["uploads"]
    assert len(uploaded) == 1
    assert uploaded[0]["title"] == "test_document.txt"

    search_a = client_a.get(
        "/api/guest/search",
        params={"q": unique_word},
    )
    assert search_a.status_code == 200, search_a.text
    assert any(
        item["title"] == "test_document.txt"
        for item in search_a.json()["matches"]
    )

    search_b = client_b.get(
        "/api/guest/search",
        params={"q": unique_word},
    )
    assert search_b.status_code == 200, search_b.text
    assert search_b.json()["matches"] == []

    private = client_b.get("/api/documents")
    assert private.status_code == 401, private.text

    reset = client_a.post("/api/guest/new-chat")
    assert reset.status_code == 200, reset.text

    documents_after = client_a.get("/api/guest/documents")
    assert len(documents_after.json()["uploads"]) == 1

    reset_all = client_a.post("/api/guest/reset")
    assert reset_all.status_code == 200, reset_all.text

    documents_final = client_a.get("/api/guest/documents")
    assert documents_final.json()["uploads"] == []

    print("ALL GUEST API TESTS PASSED")


if __name__ == "__main__":
    main()
