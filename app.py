from __future__ import annotations

import pandas as pd
import streamlit as st

from db import (
    ASSIGNMENT_TYPE_OPTIONS,
    PRIORITY_OPTIONS,
    STATUS_OPTIONS,
    create_task,
    delete_task,
    get_task,
    init_db,
    list_tasks,
    quick_update_status,
    task_rows_to_dicts,
    update_task,
)

st.set_page_config(page_title="Accton Work Hub Demo v2", layout="wide")
init_db()

# =========================
# Demo users for local login
# =========================
USERS = {
    "angel": {
        "password": "1234",
        "name": "Angel",
        "role": "Employee",
    },
    "vivian": {
        "password": "1234",
        "name": "Vivian",
        "role": "Manager",
    },
    "ben": {
        "password": "1234",
        "name": "Ben",
        "role": "Employee",
    },
    "ken": {
        "password": "1234",
        "name": "Ken",
        "role": "Manager",
    },
    "cindy": {
        "password": "1234",
        "name": "Cindy",
        "role": "Employee",
    },
    "mia": {
        "password": "1234",
        "name": "Mia",
        "role": "Manager",
    },
}

# =========================
# Session state
# =========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None

if "display_name" not in st.session_state:
    st.session_state.display_name = None

if "user_role" not in st.session_state:
    st.session_state.user_role = None


def show_login() -> None:
    st.title("Accton Work Hub")
    st.subheader("Login")
    st.caption("Please sign in to continue.")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            key = username.strip().lower()
            user = USERS.get(key)

            if user and user["password"] == password:
                st.session_state.logged_in = True
                st.session_state.username = key
                st.session_state.display_name = user["name"]
                st.session_state.user_role = user["role"]
                st.success("Login successful.")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    st.markdown("---")
    st.markdown("### Demo accounts")
    st.code(
        "angel / 1234\n"
        "vivian / 1234\n"
        "ben / 1234\n"
        "ken / 1234\n"
        "cindy / 1234\n"
        "mia / 1234"
    )


# =========================
# Block app if not logged in
# =========================
if not st.session_state.logged_in:
    show_login()
    st.stop()

# =========================
# Logged-in user info
# =========================
role = st.session_state.user_role
current_user = st.session_state.display_name

rows = list_tasks()
tasks = task_rows_to_dicts(rows)
df = pd.DataFrame(tasks)

if df.empty:
    df = pd.DataFrame(columns=[
        "id", "title", "description", "source", "source_ref", "created_by",
        "assigned_by", "owner_name", "assignment_type", "status", "priority",
        "due_date", "created_at", "updated_at", "started_at", "completed_at", "tags"
    ])

st.title("Accton Work Hub Demo v2")
st.caption("Dual-role task collaboration demo: Employee View + Manager View")

with st.sidebar:
    st.header("Account")
    st.markdown(f"**Signed in as:** {current_user}")
    st.markdown(f"**Role:** {role}")

    if st.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.display_name = None
        st.session_state.user_role = None
        st.rerun()

    st.markdown("---")
    st.header("Create Task")

    default_assignment_type = "Peer Collaboration" if role == "Employee" else "Manager Assigned"

    with st.form("create_task_form", clear_on_submit=True):
        title = st.text_input("Task title")
        description = st.text_area("Description", height=100)
        created_by = st.text_input("Created by", value=current_user)
        assigned_by = st.text_input("Assigned by", value=current_user)
        owner_name = st.text_input("Owner", value=current_user)
        assignment_type = st.selectbox(
            "Assignment type",
            ASSIGNMENT_TYPE_OPTIONS,
            index=ASSIGNMENT_TYPE_OPTIONS.index(default_assignment_type)
        )
        priority = st.selectbox("Priority", PRIORITY_OPTIONS, index=1)
        status = st.selectbox("Initial status", STATUS_OPTIONS, index=0)
        due_date = st.text_input("Due date (YYYY-MM-DD)", value="")
        source = st.selectbox("Source", ["Manual", "Outlook", "Teams"])
        source_ref = st.text_input("Source reference", placeholder="optional")
        tags = st.text_input("Tags", placeholder="ex: AI,proposal,email")
        submitted = st.form_submit_button("Create", use_container_width=True)

        if submitted:
            if not title.strip():
                st.error("Task title is required.")
            else:
                create_task(
                    title=title.strip(),
                    description=description.strip(),
                    created_by=created_by.strip() or current_user,
                    assigned_by=assigned_by.strip() or current_user,
                    owner_name=owner_name.strip() or current_user,
                    assignment_type=assignment_type,
                    priority=priority,
                    status=status,
                    due_date=due_date.strip() or None,
                    source=source,
                    source_ref=source_ref.strip() or None,
                    tags=tags.strip() or None,
                )
                st.success("Task created.")
                st.rerun()

# =========================
# Employee View
# =========================
if role == "Employee":
    st.subheader(f"Employee View — {current_user}")

    my_assigned = df[df["owner_name"] == current_user].copy()
    my_created = df[df["created_by"] == current_user].copy()
    my_assigned_out = df[df["assigned_by"] == current_user].copy()
    my_self = df[
        (df["owner_name"] == current_user) &
        (df["assignment_type"] == "Self-created")
    ].copy()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Assigned to me", len(my_assigned))
    c2.metric("In Progress", int((my_assigned["status"] == "In Progress").sum()) if not my_assigned.empty else 0)
    c3.metric("Done", int((my_assigned["status"] == "Done").sum()) if not my_assigned.empty else 0)
    c4.metric("Created by me", len(my_created))

    st.markdown("### Tasks assigned to me")
    assigned_cols = [
        "id", "title", "assigned_by", "assignment_type",
        "status", "priority", "due_date", "updated_at", "tags"
    ]
    if not my_assigned.empty:
        st.dataframe(my_assigned[assigned_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No tasks assigned to you.")

    st.markdown("### Tasks I assigned to others")
    out_cols = [
        "id", "title", "owner_name", "assignment_type",
        "status", "priority", "due_date", "updated_at", "tags"
    ]
    if not my_assigned_out.empty:
        st.dataframe(my_assigned_out[out_cols], use_container_width=True, hide_index=True)
    else:
        st.info("You have not assigned any tasks to others yet.")

    st.markdown("### My self-created tasks")
    self_cols = ["id", "title", "status", "priority", "due_date", "updated_at", "tags"]
    if not my_self.empty:
        st.dataframe(my_self[self_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No self-created tasks yet.")

    st.markdown("### Quick status update")
    updatable = my_assigned["id"].tolist()
    if updatable:
        q1, q2 = st.columns([1, 1])
        task_id = q1.selectbox("Task ID", updatable)
        new_status = q2.selectbox("New status", STATUS_OPTIONS)
        if st.button("Apply my status update", use_container_width=True):
            quick_update_status(int(task_id), new_status)
            st.success("Status updated.")
            st.rerun()
    else:
        st.info("No tasks available for status update.")

# =========================
# Manager View
# =========================
else:
    st.subheader("Manager View")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total tasks", len(df))
    col2.metric("Done", int((df["status"] == "Done").sum()) if not df.empty else 0)
    col3.metric("In Progress", int((df["status"] == "In Progress").sum()) if not df.empty else 0)
    col4.metric("Not Started", int((df["status"] == "Not Started").sum()) if not df.empty else 0)

    left, right = st.columns([1.3, 1])

    with left:
        st.markdown("### Team summary by owner")
        if not df.empty:
            owner_summary = (
                df.groupby(["owner_name", "status"])
                .size()
                .unstack(fill_value=0)
                .reset_index()
                .sort_values("owner_name")
            )
            st.dataframe(owner_summary, use_container_width=True, hide_index=True)
        else:
            st.info("No tasks yet.")

    with right:
        st.markdown("### Assignment type summary")
        if not df.empty:
            type_summary = (
                df["assignment_type"]
                .value_counts()
                .rename_axis("assignment_type")
                .reset_index(name="count")
            )
            st.dataframe(type_summary, use_container_width=True, hide_index=True)
        else:
            st.info("No tasks yet.")

    st.markdown("---")
    st.subheader("Team Task Board")

    f1, f2, f3, f4 = st.columns(4)
    owner_filter = f1.multiselect(
        "Owner",
        sorted(df["owner_name"].dropna().unique().tolist()) if not df.empty else []
    )
    status_filter = f2.multiselect(
        "Status",
        sorted(df["status"].dropna().unique().tolist()) if not df.empty else []
    )
    assign_filter = f3.multiselect(
        "Assigned by",
        sorted(df["assigned_by"].dropna().unique().tolist()) if not df.empty else []
    )
    type_filter = f4.multiselect(
        "Assignment type",
        sorted(df["assignment_type"].dropna().unique().tolist()) if not df.empty else []
    )

    filtered = df.copy()
    if owner_filter:
        filtered = filtered[filtered["owner_name"].isin(owner_filter)]
    if status_filter:
        filtered = filtered[filtered["status"].isin(status_filter)]
    if assign_filter:
        filtered = filtered[filtered["assigned_by"].isin(assign_filter)]
    if type_filter:
        filtered = filtered[filtered["assignment_type"].isin(type_filter)]

    show_cols = [
        "id", "title", "owner_name", "assigned_by", "created_by", "assignment_type",
        "status", "priority", "due_date", "source", "updated_at", "completed_at", "tags"
    ]

    if not filtered.empty:
        st.dataframe(filtered[show_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No tasks match current filters.")

    st.markdown("### Quick status update")
    if not filtered.empty:
        q1, q2, q3 = st.columns([1, 1, 1.4])
        task_id = q1.selectbox("Task ID", filtered["id"].tolist())
        new_status = q2.selectbox("New status", STATUS_OPTIONS, key="manager_status")
        if q3.button("Apply status update", use_container_width=True):
            quick_update_status(int(task_id), new_status)
            st.success("Status updated.")
            st.rerun()
    else:
        st.info("No filtered tasks available.")

    st.markdown("---")
    st.subheader("Edit / Delete Task")

    task_options = filtered["id"].tolist() if not filtered.empty else df["id"].tolist()
    if len(task_options) > 0:
        selected_id = st.selectbox("Select task to edit", task_options)
        task = get_task(int(selected_id))

        if task:
            with st.form("edit_task_form"):
                e_title = st.text_input("Title", value=task["title"])
                e_description = st.text_area("Description", value=task["description"] or "", height=100)
                e_created_by = st.text_input("Created by", value=task["created_by"])
                e_assigned_by = st.text_input("Assigned by", value=task["assigned_by"])
                e_owner = st.text_input("Owner", value=task["owner_name"])
                e_assignment_type = st.selectbox(
                    "Assignment type",
                    ASSIGNMENT_TYPE_OPTIONS,
                    index=ASSIGNMENT_TYPE_OPTIONS.index(task["assignment_type"])
                )
                e_status = st.selectbox(
                    "Status",
                    STATUS_OPTIONS,
                    index=STATUS_OPTIONS.index(task["status"])
                )
                e_priority = st.selectbox(
                    "Priority",
                    PRIORITY_OPTIONS,
                    index=PRIORITY_OPTIONS.index(task["priority"])
                )
                e_due = st.text_input("Due date (YYYY-MM-DD)", value=task["due_date"] or "")
                e_tags = st.text_input("Tags", value=task["tags"] or "")
                c1, c2 = st.columns(2)
                save_btn = c1.form_submit_button("Save changes", use_container_width=True)
                del_btn = c2.form_submit_button("Delete task", use_container_width=True)

                if save_btn:
                    update_task(
                        int(selected_id),
                        title=e_title.strip(),
                        description=e_description.strip(),
                        created_by=e_created_by.strip(),
                        assigned_by=e_assigned_by.strip(),
                        owner_name=e_owner.strip(),
                        assignment_type=e_assignment_type,
                        status=e_status,
                        priority=e_priority,
                        due_date=e_due.strip() or None,
                        tags=e_tags.strip() or None,
                    )
                    st.success("Task updated.")
                    st.rerun()

                if del_btn:
                    delete_task(int(selected_id))
                    st.warning("Task deleted.")
                    st.rerun()
    else:
        st.info("No tasks to edit.")

    st.markdown("---")
    st.subheader("Monthly Report Export")

    if not df.empty:
        report_df = df.copy()
        report_df["month"] = report_df["due_date"].fillna("").astype(str).str[:7]
        month_options = sorted([m for m in report_df["month"].unique().tolist() if m])

        selected_month = st.selectbox(
            "Select month",
            month_options if month_options else ["No month"]
        )

        if month_options:
            month_df = report_df[report_df["month"] == selected_month].copy()

            st.markdown("#### Summary")
            summary = (
                month_df.groupby(["owner_name", "status"])
                .size()
                .unstack(fill_value=0)
                .reset_index()
                .sort_values("owner_name")
            )
            st.dataframe(summary, use_container_width=True, hide_index=True)

            csv_bytes = month_df.drop(columns=["month"]).to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="Download monthly report CSV",
                data=csv_bytes,
                file_name=f"task_report_{selected_month}.csv",
                mime="text/csv",
            )

st.markdown("---")
st.markdown(
    '''
    **Current demo scope**
    - Login screen
    - Employee View
    - Manager View
    - Manager Assigned / Peer Collaboration / Self-created
    - Monthly report export

    **Suggested next phase**
    - Anonymous survey module
    - Role-based access control
    - Teams / Outlook integration
    - Auto monthly digest to manager
    '''
)