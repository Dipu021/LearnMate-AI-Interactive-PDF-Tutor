# client_cli.py
# Interactive terminal client for the Realtime RAG API.
# Usage: python client_cli.py

import os
import sys
import requests

BASE_URL = os.getenv("RAG_API_URL", "http://localhost:8000")

HELP_TEXT = """
Commands:
  upload <path/to/file.pdf>   Upload a PDF or image into the current session
  ask <your question>          Ask a question about uploaded documents
  info                         Show session info (documents, chunk count)
  clear                        Clear conversation history (keeps documents)
  new                          Start a new session (uploads reset)
  session                      Print current session ID
  help                         Show this help
  exit / quit                  Exit
"""


def create_session() -> str:
    resp = requests.post(f"{BASE_URL}/session/create")
    resp.raise_for_status()
    sid = resp.json()["session_id"]
    print(f"[New session] {sid}")
    return sid


def upload_file(session_id: str, path: str):
    path = path.strip()
    if not os.path.isfile(path):
        print(f"[Error] File not found: {path}")
        return

    filename = os.path.basename(path)
    with open(path, "rb") as f:
        resp = requests.post(
            f"{BASE_URL}/upload",
            params={"session_id": session_id},
            files={"file": (filename, f)},
        )

    if resp.ok:
        print(f"[Upload] {resp.json()['message']}")
    else:
        print(f"[Upload Error] {resp.status_code}: {resp.json().get('detail', resp.text)}")


def ask_question(session_id: str, query: str):
    resp = requests.post(
        f"{BASE_URL}/query",
        json={"session_id": session_id, "query": query},
    )

    if resp.ok:
        data = resp.json()
        print(f"\nAnswer: {data['answer']}\n")
    else:
        print(f"[Query Error] {resp.status_code}: {resp.json().get('detail', resp.text)}")


def show_info(session_id: str):
    resp = requests.get(f"{BASE_URL}/session/{session_id}")
    if resp.ok:
        info = resp.json()
        print(f"\nSession : {info['session_id']}")
        print(f"Chunks  : {info['total_chunks']}")
        print(f"Docs    : {', '.join(info['documents']) if info['documents'] else 'None'}\n")
    else:
        print(f"[Info Error] {resp.json().get('detail', resp.text)}")


def clear_history(session_id: str):
    resp = requests.post(f"{BASE_URL}/clear-history/{session_id}")
    if resp.ok:
        print(f"[History] {resp.json()['message']}")
    else:
        print(f"[Error] {resp.json().get('detail', resp.text)}")


def check_server():
    try:
        resp = requests.get(f"{BASE_URL}/health", timeout=3)
        resp.raise_for_status()
    except Exception:
        print(f"[Error] Cannot reach server at {BASE_URL}")
        print("  Make sure uvicorn is running: uvicorn app_realtime:app --reload --port 8000")
        sys.exit(1)


def main():
    check_server()
    print("Realtime RAG CLI — type 'help' for commands")

    session_id = create_session()
    print(HELP_TEXT)

    while True:
        try:
            line = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not line:
            continue

        parts = line.split(" ", 1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd in ("exit", "quit"):
            print("Goodbye.")
            break

        elif cmd == "help":
            print(HELP_TEXT)

        elif cmd == "session":
            print(f"Current session: {session_id}")

        elif cmd == "new":
            session_id = create_session()

        elif cmd == "upload":
            if not arg:
                print("Usage: upload <path/to/file>")
            else:
                upload_file(session_id, arg)

        elif cmd == "ask":
            if not arg:
                print("Usage: ask <your question>")
            else:
                ask_question(session_id, arg)

        elif cmd == "info":
            show_info(session_id)

        elif cmd == "clear":
            clear_history(session_id)

        else:
            # Treat anything that isn't a command as a direct question
            ask_question(session_id, line)


if __name__ == "__main__":
    main()
