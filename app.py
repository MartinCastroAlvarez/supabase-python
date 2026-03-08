"""
Demo script: authenticate with Supabase, store a note, and retrieve it.

Requires SUPABASE_URL and SUPABASE_ANON_KEY in the environment (or .env).
Run with: poetry run python app.py (or npm run test).
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from supabase import Client, create_client

# Load .env from project root (where app.py lives)
load_dotenv(Path(__file__).resolve().parent / ".env")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "http://127.0.0.1:54321")
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "")


def main() -> None:
    if not SUPABASE_ANON_KEY:
        print(
            "Error: SUPABASE_ANON_KEY is not set. "
            "Run 'npm run dev' and copy the anon key into .env (see README).",
            file=sys.stderr,
        )
        sys.exit(1)

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

    # 1. Sign in (or sign up if first run)
    email = "demo@example.com"
    password = "demo-password-123"

    try:
        supabase.auth.sign_in_with_password({"email": email, "password": password})
        print("Signed in:", email)
    except Exception as e:
        err_msg = str(e).lower()
        if "connection refused" in err_msg or "errno 61" in err_msg:
            print(
                "Error: Cannot reach Supabase. Start it first in another terminal:\n"
                "  npm run dev\n"
                "Then run this again (npm run test).",
                file=sys.stderr,
            )
            sys.exit(1)
        try:
            supabase.auth.sign_up({"email": email, "password": password})
            print("Signed up:", email)
        except Exception as e2:
            print("Auth failed:", e2, file=sys.stderr)
            sys.exit(1)

    user = supabase.auth.get_user().user
    if not user:
        print("Error: no authenticated user", file=sys.stderr)
        sys.exit(1)

    # 2. Insert a note (requires auth; RLS allows only own rows)
    note = {
        "user_id": user.id,
        "title": "Hello from app.py",
        "content": "This note was stored and will be retrieved.",
    }
    insert_response = supabase.table("user_notes").insert(note).execute()
    if not insert_response.data:
        print("Error: insert returned no data", file=sys.stderr)
        sys.exit(1)

    inserted = insert_response.data[0]
    note_id = inserted["id"]
    print("Stored note with id:", note_id)

    # 3. Retrieve the note
    select_response = supabase.table("user_notes").select("*").eq("id", note_id).execute()
    if not select_response.data:
        print("Error: could not retrieve note", file=sys.stderr)
        sys.exit(1)

    retrieved = select_response.data[0]
    print("Retrieved note:", retrieved["title"], "-", retrieved["content"])
    print("Done. Authentication and database flow OK.")


if __name__ == "__main__":
    main()
