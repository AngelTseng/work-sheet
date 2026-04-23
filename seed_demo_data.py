from db import reset_db, create_task

def main() -> None:
    reset_db()

    sample_tasks = [
        {
            "title": "Prepare monthly procurement summary",
            "description": "Summarize PR / PO progress for April.",
            "created_by": "Vivian",
            "assigned_by": "Vivian",
            "owner_name": "Angel",
            "assignment_type": "Manager Assigned",
            "status": "In Progress",
            "priority": "High",
            "due_date": "2026-04-28",
            "source": "Manual",
            "tags": "procurement,monthly",
        },
        {
            "title": "Reply to vendor lead time confirmation",
            "description": "Draft a polite response and confirm revised ship date.",
            "created_by": "Vivian",
            "assigned_by": "Vivian",
            "owner_name": "Angel",
            "assignment_type": "Manager Assigned",
            "status": "Not Started",
            "priority": "Medium",
            "due_date": "2026-04-24",
            "source": "Outlook",
            "source_ref": "MAIL-DEMO-001",
            "tags": "email,vendor",
        },
        {
            "title": "Update hardware BOM change log",
            "description": "Record latest capacitor and connector changes.",
            "created_by": "Ken",
            "assigned_by": "Ken",
            "owner_name": "Ben",
            "assignment_type": "Manager Assigned",
            "status": "Done",
            "priority": "High",
            "due_date": "2026-04-20",
            "source": "Manual",
            "tags": "BOM,hardware",
        },
        {
            "title": "Draft internal AI workflow proposal",
            "description": "Create a 1-page concept for task dashboard + survey module.",
            "created_by": "Vivian",
            "assigned_by": "Vivian",
            "owner_name": "Angel",
            "assignment_type": "Manager Assigned",
            "status": "In Progress",
            "priority": "High",
            "due_date": "2026-04-30",
            "source": "Teams",
            "source_ref": "TEAMS-DEMO-001",
            "tags": "AI,proposal",
        },
        {
            "title": "Collect event attendance preferences",
            "description": "Prepare anonymous survey questions for department activity.",
            "created_by": "Mia",
            "assigned_by": "Mia",
            "owner_name": "Cindy",
            "assignment_type": "Manager Assigned",
            "status": "Not Started",
            "priority": "Low",
            "due_date": "2026-05-03",
            "source": "Manual",
            "tags": "survey,activity",
        },
        {
            "title": "Check draft wording for supplier reply",
            "description": "Please help review tone and wording before sending.",
            "created_by": "Angel",
            "assigned_by": "Angel",
            "owner_name": "Ben",
            "assignment_type": "Peer Collaboration",
            "status": "In Progress",
            "priority": "Medium",
            "due_date": "2026-04-25",
            "source": "Teams",
            "tags": "collaboration,email",
        },
        {
            "title": "Prepare my own learning plan",
            "description": "List target skills and monthly milestones for AI workflow projects.",
            "created_by": "Angel",
            "assigned_by": "Angel",
            "owner_name": "Angel",
            "assignment_type": "Self-created",
            "status": "Not Started",
            "priority": "Medium",
            "due_date": "2026-04-29",
            "source": "Manual",
            "tags": "self,planning",
        },
    ]

    for item in sample_tasks:
        create_task(**item)

    print("Demo data v2 created successfully.")

if __name__ == "__main__":
    main()