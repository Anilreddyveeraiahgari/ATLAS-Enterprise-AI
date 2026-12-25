import getpass

import httpx

BASE_URL = "http://127.0.0.1:8001"


def main():
    email = input("Email: ").strip().lower()
    password = getpass.getpass("Password: ")

    with httpx.Client(timeout=180) as client:

        # 1. Authenticate user
        login = client.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": email,
                "password": password,
            },
        )
        login.raise_for_status()

        token = login.json()["access_token"]
        client.headers.update({
            "Authorization": f"Bearer {token}"
        })

        print("PASS: Authentication")

        # 2. Verify authenticated identity
        identity = client.get(f"{BASE_URL}/api/auth/me")
        identity.raise_for_status()

        print("PASS: User identity")

        # 3. First question
        first = client.post(
            f"{BASE_URL}/api/chat",
            json={
                "question": (
                    "How many annual leave days "
                    "do employees receive?"
                )
            },
        )
        first.raise_for_status()
        first_data = first.json()

        print("\nFIRST ANSWER:")
        print(first_data["answer"])
        print("STATUS:", first_data.get("status"))
        print("SOURCES:", len(first_data.get("sources", [])))

        conversation_id = first_data["conversation_id"]

        assert conversation_id, "Missing conversation ID"

        # 4. Follow-up question
        second = client.post(
            f"{BASE_URL}/api/chat",
            json={
                "question": (
                    "How many of those days "
                    "can be carried forward?"
                ),
                "conversation_id": conversation_id,
            },
        )
        second.raise_for_status()
        second_data = second.json()

        assert second_data["conversation_id"] == conversation_id, (
            "Conversation ID mismatch"
        )

        print("\nSECOND ANSWER:")
        print(second_data["answer"])
        print("STATUS:", second_data.get("status"))
        print("SOURCES:", len(second_data.get("sources", [])))

        # 5. Verify PostgreSQL conversation history
        history = client.get(
            f"{BASE_URL}/api/conversations/"
            f"{conversation_id}/messages"
        )
        history.raise_for_status()

        messages = history.json()["messages"]

        print("\nCONVERSATION ID:", conversation_id)
        print("SAVED MESSAGES:", len(messages))

        assert len(messages) == 4, (
            f"Expected 4 messages, found {len(messages)}"
        )

        print("PASS: Conversation continuity")
        print("PASS: Conversation history")

        print("\nSUCCESS: Conversation memory saved correctly!")


if __name__ == "__main__":
    main()