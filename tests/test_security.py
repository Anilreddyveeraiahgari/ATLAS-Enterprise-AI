
import getpass
import secrets
import uuid

import httpx

BASE = "http://127.0.0.1:8001"

def check(response, expected, name):
    if response.status_code != expected:
        print(f"FAIL: {name}")
        print("HTTP:", response.status_code)
        print("Response:", response.text[:500])
        raise SystemExit(1)
    print(f"PASS: {name} ({expected})")


def login(client, email, password):
    response = client.post(
        f"{BASE}/api/auth/login",
        data={"username": email, "password": password},
    )
    check(response, 200, "Login")
    return {
        "Authorization": (
            "Bearer " + response.json()["access_token"]
        )
    }


def main():
    email = input("Registered user email: ").strip().lower()
    password = getpass.getpass("Password: ")

    with httpx.Client(timeout=180) as client:
        headers_a = login(client, email, password)

        me = client.get(
            f"{BASE}/api/auth/me",
            headers=headers_a,
        )
        check(me, 200, "Authenticated identity")
        user_a = me.json()

        user_b_email = (
            f"atlas-test-{uuid.uuid4().hex[:12]}@example.com"
        )
        user_b_password = secrets.token_urlsafe(20)

        registration = client.post(
            f"{BASE}/api/auth/register",
            json={
                "email": user_b_email,
                "password": user_b_password,
            },
        )
        check(registration, 200, "Second test user registration")

        headers_b = login(
            client,
            user_b_email,
            user_b_password,
        )

        me_b = client.get(
            f"{BASE}/api/auth/me",
            headers=headers_b,
        )
        check(me_b, 200, "Second user identity")

        assert user_a["id"] != me_b.json()["id"]

        marker = "AXIOM-" + uuid.uuid4().hex[:16].upper()
        document_text = (
            f"Private test document. "
            f"The confidential project access code is {marker}. "
            f"Only the document owner should retrieve this code."
        )

        upload = client.post(
            f"{BASE}/api/local/upload",
            headers=headers_a,
            files={
                "file": (
                    "private_security_test.txt",
                    document_text.encode(),
                    "text/plain",
                )
            },
        )
        check(upload, 200, "User A document upload")

        document_id = upload.json()["document_id"]

        query = "What is the confidential project access code?"

        search_a = client.get(
            f"{BASE}/api/local/search",
            headers=headers_a,
            params={"q": query, "top_k": 10},
        )
        check(search_a, 200, "User A document search")

        matches_a = search_a.json()["matches"]

        assert any(
            m.get("metadata", {}).get("document_id")
            == document_id
            for m in matches_a
        ), "User A could not retrieve their document"

        print("PASS: User A can retrieve own document")

        search_b = client.get(
            f"{BASE}/api/local/search",
            headers=headers_b,
            params={"q": query, "top_k": 10},
        )
        check(search_b, 200, "User B document search")

        matches_b = search_b.json()["matches"]

        assert not any(
            m.get("metadata", {}).get("document_id")
            == document_id
            or marker in m.get("text", "")
            for m in matches_b
        ), "SECURITY FAILURE: User B retrieved User A's document"

        print("PASS: User B cannot retrieve User A's document")

        chat_a = client.post(
            f"{BASE}/api/chat",
            headers=headers_a,
            json={"question": query},
        )
        check(chat_a, 200, "User A authenticated chat")

        conversation_id = chat_a.json()["conversation_id"]

        own_history = client.get(
            f"{BASE}/api/conversations/{conversation_id}/messages",
            headers=headers_a,
        )
        check(own_history, 200, "User A conversation history")

        other_history = client.get(
            f"{BASE}/api/conversations/{conversation_id}/messages",
            headers=headers_b,
        )
        check(other_history, 404, "Cross-user history blocked")

        stolen_followup = client.post(
            f"{BASE}/api/chat",
            headers=headers_b,
            json={
                "question": "Continue this conversation",
                "conversation_id": conversation_id,
            },
        )
        check(stolen_followup, 404, "Cross-user follow-up blocked")

        chat_b = client.post(
            f"{BASE}/api/chat",
            headers=headers_b,
            json={"question": query},
        )
        check(chat_b, 200, "User B authenticated chat")

        result_b = chat_b.json()
        assert marker not in result_b.get("answer", "")
        assert all(
            s.get("document_id") != document_id
            for s in result_b.get("sources", [])
        ), "SECURITY FAILURE: User B chat accessed User A's source"

        print("PASS: User B chat cannot access private evidence")

        admin = client.get(
            f"{BASE}/api/admin/metrics",
            headers=headers_b,
        )
        check(admin, 403, "Standard user blocked from admin metrics")

        anonymous = client.get(
            f"{BASE}/api/local/search",
            params={"q": query},
        )
        check(anonymous, 401, "Anonymous search blocked")

        print("\nALL SECURITY TESTS PASSED")


if __name__ == "__main__":
    main()
