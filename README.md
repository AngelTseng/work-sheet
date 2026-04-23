# Accton Work Hub Demo v2

This version adds:

- **Dual interface**: Employee View / Manager View
- **Collaboration tasks**: colleagues can assign tasks to each other
- **Assignment types**:
  - `Manager Assigned`
  - `Peer Collaboration`
  - `Self-created`

## Main changes from v1

### Data model
Old:
- `manager_name`
- `owner_name`

New:
- `created_by`
- `assigned_by`
- `owner_name`
- `assignment_type`

This better matches real collaboration patterns.

## Features

### Employee View
- My summary
- Tasks assigned to me
- Tasks I assigned to others
- Tasks I created for myself
- Quick status update
- Create task

### Manager View
- Team summary
- Team task board
- Assign task
- Edit / delete task
- Monthly report export

## Quick start

```bash
pip install -r requirements.txt
python seed_demo_data.py
python -m streamlit run app.py
```

## Important

If you already ran v1 before, use the new folder and run:

```bash
python seed_demo_data.py
```

This will rebuild the SQLite DB for the new schema.

## Suggested demo flow

1. Start in **Employee View**
2. Show:
   - "Tasks assigned to me"
   - "Tasks I assigned to others"
   - quick status update
3. Switch to **Manager View**
4. Show team summary and team task board
5. Create a new collaboration task
6. Export monthly report

## Next phase ideas

- Survey module
- Role-based login
- Teams integration
- Outlook add-in button
- Automatic monthly email digest