import json
import urllib.request

URL = "http://127.0.0.1:5000/webhook"

headers = {
    "Content-Type": "application/json",
}

push_payload = {
    "after": "abcdef123456",
    "pusher": {"name": "test-user"},
    "ref": "refs/heads/main"
}

pr_opened_payload = {
    "action": "opened",
    "number": 42,
    "pull_request": {
        "user": {"login": "contributor"},
        "head": {"ref": "feature-branch"},
        "base": {"ref": "main"}
    }
}


def post(payload, event_name):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode("utf-8"), headers={**headers, "X-GitHub-Event": event_name})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            body = resp.read().decode()
            print(f"{event_name} -> {resp.status}: {body}")
    except Exception as e:
        print(f"{event_name} -> error: {e}")


if __name__ == "__main__":
    print("Sending push event...")
    post(push_payload, "push")

    print("Sending pull_request opened event...")
    post(pr_opened_payload, "pull_request")
