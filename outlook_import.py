from __future__ import annotations

import sys
from typing import Any

from db import init_db, create_task

try:
    import win32com.client  # type: ignore
except Exception as exc:
    print("pywin32 / Outlook COM is not available:", exc)
    sys.exit(1)

MAX_ITEMS = 20

def choose() -> list[int]:
    print("\nSelect message numbers to import, comma-separated. Example: 1,3,5")
    raw = input("Your selection: ").strip()
    if not raw:
        return []
    result = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            result.append(int(part))
        except ValueError:
            pass
    return result

def main() -> None:
    init_db()

    outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
    inbox = outlook.GetDefaultFolder(6)
    items = inbox.Items
    items.Sort("[ReceivedTime]", True)

    emails: list[dict[str, Any]] = []
    count = 0
    for item in items:
        if count >= MAX_ITEMS:
            break
        try:
            subject = str(getattr(item, "Subject", "") or "").strip()
            sender = str(getattr(item, "SenderName", "") or "").strip()
            body = str(getattr(item, "Body", "") or "").strip()
            received = str(getattr(item, "ReceivedTime", "") or "").strip()
            entry_id = str(getattr(item, "EntryID", "") or "").strip()
        except Exception:
            continue
        if not subject:
            continue
        emails.append({
            "subject": subject,
            "sender": sender,
            "body": body[:1200],
            "received": received,
            "entry_id": entry_id,
        })
        count += 1

    if not emails:
        print("No emails found.")
        return

    print("\nRecent Outlook emails:")
    for i, mail in enumerate(emails, start=1):
        print(f"[{i}] {mail['subject']}")
        print(f"    From: {mail['sender']}")
        print(f"    Received: {mail['received']}")

    picked = choose()
    if not picked:
        print("No emails selected.")
        return

    created_by = input("Created by [Angel]: ").strip() or "Angel"
    assigned_by = input("Assigned by [Angel]: ").strip() or "Angel"
    owner_name = input("Owner name [Angel]: ").strip() or "Angel"
    due_date = input("Due date YYYY-MM-DD [blank allowed]: ").strip() or None
    assignment_type = input("Assignment type [Peer Collaboration]: ").strip() or "Peer Collaboration"

    created = 0
    for idx in picked:
        if idx < 1 or idx > len(emails):
            continue
        mail = emails[idx - 1]
        create_task(
            title=mail["subject"],
            description=mail["body"],
            created_by=created_by,
            assigned_by=assigned_by,
            owner_name=owner_name,
            assignment_type=assignment_type,
            status="Not Started",
            priority="Medium",
            due_date=due_date,
            source="Outlook",
            source_ref=mail["entry_id"],
            tags="email,imported",
        )
        created += 1

    print(f"Created {created} task(s).")

if __name__ == "__main__":
    main()