
import getpass
import httpx

BASE_URL = "http://127.0.0.1:8001"


def main():
    email = input("Email: ").strip().lower()
    password = getpass.getpass("Password: ")

    with httpx.Client(timeout=180) as client:

        # 1. Login
        response = client.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": email,
                "password": password,
            },
        )

        print("Login status:", response.status_code)
        response.raise_for_status()

        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Verify JWT identity
        response = client.get(
            f"{BASE_URL}/api/auth/me",
            headers=headers,
        )

        print("User verification:", response.status_code)
        response.raise_for_status()

        user = response.json()

        print("Authenticated email:", user["email"])
        print("Role:", user["role"])

        # 3. Test authenticated RAG
        response = client.post(
            f"{BASE_URL}/api/chat",
            headers=headers,
            json={
                "question":
                    "How many annual leave days do employees receive?"
            },
        )

        print("RAG status:", response.status_code)
        response.raise_for_status()

        result = response.json()

        print("\nAI ANSWER:")
        print(result.get("answer"))

        print("\nRAG STATUS:", result.get("status"))
        print("SOURCES:", len(result.get("sources", [])))
        print("CONVERSATION ID:", result.get("conversation_id"))

        print("\nSUCCESS: JWT + RAG API request completed.")


if __name__ == "__main__":
    main()
