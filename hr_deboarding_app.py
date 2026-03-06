"""
HR Deboarding / Clearance Portal - Streamlit replica
Single-file app for employee clearance tasks. Ready for Streamlit Cloud.
"""

import streamlit as st
from datetime import datetime, timedelta
import html

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HR Deboarding | Clearance",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS (match client green theme & layout) ──────────────────────────
st.markdown("""
<style>
    /* Header bar */
    .main-header {
        background: linear-gradient(90deg, #1a5f2a 0%, #2d8a3e 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        margin: -1rem -1rem 2rem -1rem;
        border-radius: 0 0 8px 8px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .company-name { font-weight: 700; font-size: 1.25rem; }
    .due-date-badge { background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 20px; font-size: 0.9rem; }
    
    /* Task list item */
    .task-item {
        padding: 14px 16px;
        border-radius: 8px;
        margin-bottom: 6px;
        cursor: pointer;
        border-left: 4px solid transparent;
        transition: all 0.2s;
    }
    .task-item:hover { background: #f0f7f0; }
    .task-item.selected { background: #e8f5e9; border-left-color: #2d8a3e; }
    .task-title { font-weight: 600; color: #1a1a1a; }
    .task-meta { font-size: 0.8rem; color: #666; margin-top: 4px; }
    .tag-clearance { background: #2d8a3e; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; display: inline-block; margin-right: 6px; }
    .tag-due { background: #2d8a3e; color: white; padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; display: inline-block; }
    
    /* Detail card */
    .detail-card {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        margin: 1rem 0;
    }
    .detail-header { font-size: 1.1rem; color: #666; margin-bottom: 8px; }
    .clearance-status { font-size: 1.5rem; font-weight: 700; color: #1a5f2a; margin: 16px 0; }
    .employee-card {
        background: #fafafa;
        border: 1px solid #eee;
        border-radius: 12px;
        padding: 24px;
        text-align: center;
        margin: 16px 0;
    }
    .avatar {
        width: 80px; height: 80px;
        border-radius: 50%;
        background: linear-gradient(135deg, #1a5f2a, #2d8a3e);
        color: white;
        font-size: 1.75rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 12px;
    }
    .emp-name { font-size: 1.25rem; font-weight: 600; color: #1a1a1a; }
    .emp-id { color: #666; font-size: 0.9rem; }
    .emp-field { margin: 6px 0; color: #444; font-size: 0.95rem; }
    .emp-status { color: #2d8a3e; font-weight: 600; text-decoration: underline; }
    .btn-show-tasks {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #2d8a3e;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        margin-top: 12px;
    }
    .btn-show-tasks:hover { background: #1a5f2a; color: white; }
    
    /* Sidebar insight box */
    .insight-box { background: #f5f5f5; padding: 12px; border-radius: 8px; margin-top: 16px; }
    .insight-title { font-weight: 700; color: #1a5f2a; margin-bottom: 8px; }
    .insight-stat { font-size: 1.1rem; margin: 4px 0; }
    
    /* Section title */
    .section-title { font-weight: 700; color: #1a1a1a; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }
    
    /* Sub-task cards (SHOW TASKS list) */
    .subtask-card {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .subtask-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; flex-wrap: wrap; gap: 8px; }
    .subtask-meta { font-size: 0.85rem; color: #666; margin-bottom: 8px; }
    .subtask-desc { font-weight: 600; color: #1a1a1a; margin: 10px 0; }
    .tag-important { background: #c62828; color: white; padding: 2px 10px; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .tag-pending { background: #ef6c00; color: white; padding: 2px 10px; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .tag-done { background: #2e7d32; color: white; padding: 2px 10px; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .tag-overdue { background: #c62828; color: white; padding: 2px 10px; border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .subtask-field { margin: 8px 0; font-size: 0.9rem; }
    .subtask-field label { color: #555; }
</style>
""", unsafe_allow_html=True)

# ─── Mock data (demo names) ──────────────────────────────────────────────────
def get_clearance_tasks():
    return [
        {"id": "100001", "employee_name": "Dhruv Agarwal", "date": "28/02/2026, 3:57 PM", "due_in": "3 DAYS", "initials": "DA"},
        {"id": "100002", "employee_name": "Auto Nick Ács Ferenc", "date": "28/02/2026, 2:30 PM", "due_in": "3 DAYS", "initials": "AN"},
        {"id": "100003", "employee_name": "Nguyen Van A", "date": "27/02/2026, 5:20 PM", "due_in": "2 DAYS", "initials": "NVA"},
        {"id": "100004", "employee_name": "John Doe", "date": "27/02/2026, 11:58 AM", "due_in": "2 DAYS", "initials": "JD"},
        {"id": "100005", "employee_name": "James Butler", "date": "27/02/2026, 9:12 AM", "due_in": "2 DAYS", "initials": "JB"},
        {"id": "100006", "employee_name": "John David", "date": "27/02/2026, 12:59 AM", "due_in": "TOMORROW", "initials": "JV"},
        {"id": "100007", "employee_name": "Robert Brown", "date": "27/02/2026, 12:59 AM", "due_in": "TOMORROW", "initials": "RB"},
        {"id": "100008", "employee_name": "Brandy Johnson", "date": "26/02/2026, 4:15 PM", "due_in": "5 DAYS", "initials": "BJ"},
        {"id": "100009", "employee_name": "Travis Kelce", "date": "26/02/2026, 2:04 PM", "due_in": "5 DAYS", "initials": "TK"},
        {"id": "100010", "employee_name": "Sarfaraz Khan", "date": "25/02/2026, 10:00 AM", "due_in": "6 DAYS", "initials": "SK"},
    ]


def get_employee_detail(emp_id: str):
    """Return full detail for selected task (mock)."""
    tasks = get_clearance_tasks()
    task = next((t for t in tasks if t["id"] == emp_id), tasks[0])
    roles = ["Executive - Customer Care", "Pharmacist", "Associate", "Senior Associate", "Analyst", "Developer", "HR Coordinator", "Finance Associate", "Operations Lead", "Support Specialist"]
    idx = next((i for i, t in enumerate(tasks) if t["id"] == emp_id), 0)
    role = roles[idx % len(roles)]
    status = "Relieved" if idx % 3 == 0 else "Resigned"
    return {
        **task,
        "company": "Rhea Healthcare Pvt. Ltd",
        "role": role,
        "relieving_date": task["date"].split(",")[0],
        "employee_status": status,
        "assigned_to": "Sridhara H K, Prakash V, Arjun Singh R, Aman Gautam",
    }


def get_insight_stats():
    return {"task_completed": 456, "on_time_pct": 30, "delayed_pct": 70}


def get_subtasks(emp_id: str):
    """Sub-tasks for a clearance (same structure for all employees; can be made dynamic later)."""
    return [
        {
            "label": "Task 1",
            "department": "Information Technology",
            "assigned_date": "23/02/2026",
            "expected_date": "28/02/2026",
            "description": "Computer Equipment PC - monitor/s and accessories",
            "important": True,
        },
        {
            "label": "Task 2",
            "department": "Information Technology",
            "assigned_date": "23/02/2026",
            "expected_date": "28/02/2026",
            "description": "Laptop and laptop Charger",
            "important": True,
        },
        {
            "label": "Task 3",
            "department": "HR",
            "assigned_date": "23/02/2026",
            "expected_date": "28/02/2026",
            "description": "ID card and access card handover",
            "important": False,
        },
        {
            "label": "Task 4",
            "department": "Finance",
            "assigned_date": "23/02/2026",
            "expected_date": "28/02/2026",
            "description": "Final settlement and dues clearance",
            "important": True,
        },
        {
            "label": "Task 5",
            "department": "HR",
            "assigned_date": "23/02/2026",
            "expected_date": "28/02/2026",
            "description": "Exit interview and documentation",
            "important": False,
        },
    ]


# ─── Session state ──────────────────────────────────────────────────────────
if "selected_task_id" not in st.session_state:
    st.session_state.selected_task_id = get_clearance_tasks()[0]["id"]
if "show_subtasks" not in st.session_state:
    st.session_state.show_subtasks = False
# Per sub-task state: subtask_done[emp_id_idx] = True, subtask_comment[emp_id_idx] = str, etc.
if "subtask_done" not in st.session_state:
    st.session_state.subtask_done = {}
if "subtask_comment" not in st.session_state:
    st.session_state.subtask_comment = {}
# Profiles that have completed clearance (moved to Cleared section)
if "cleared_profile_ids" not in st.session_state:
    st.session_state.cleared_profile_ids = set()
# Current section: "Clearance" (inbox) or "Archive" (cleared profiles)
if "current_section" not in st.session_state:
    st.session_state.current_section = "Clearance"
# When True, hide the "All Messages" list and show only the selected profile's task (full width)
if "single_profile_view" not in st.session_state:
    st.session_state.single_profile_view = False


def all_subtasks_done(emp_id: str) -> bool:
    """True if every sub-task for this profile is marked DONE."""
    subtasks = get_subtasks(emp_id)
    for idx in range(1, len(subtasks) + 1):
        if not st.session_state.subtask_done.get(f"{emp_id}_{idx}", False):
            return False
    return True


def render_profile_detail(selected_id: str):
    """Render the selected profile's clearance task and sub-tasks (used in list view and single-profile view)."""
    emp = get_employee_detail(selected_id)
    st.markdown(f"### Clearance task for {emp['employee_name']} (#{emp['id']})")
    st.caption(f"From: System  \nTo: {emp['assigned_to']}")
    st.markdown(f'<span class="tag-due">DUE IN: {emp["due_in"]}</span>', unsafe_allow_html=True)
    st.markdown('<p class="clearance-status">Employee\'s clearance is initiated</p>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="employee-card">
        <div class="avatar">{emp['initials']}</div>
        <div class="emp-name">{emp['employee_name']} (#{emp['id']})</div>
        <div class="emp-field">{emp['company']}</div>
        <div class="emp-field">{emp['role']}</div>
        <div class="emp-field">Relieving Date: {emp['relieving_date']}</div>
        <div class="emp-field">Employee status: <span class="emp-status">{emp['employee_status']}</span></div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("▼ SHOW TASKS" if not st.session_state.show_subtasks else "▲ HIDE TASKS", key="btn_show_tasks_main"):
        st.session_state.show_subtasks = not st.session_state.show_subtasks
        st.rerun()

    if st.session_state.get("show_subtasks"):
        emp_task_date = emp["date"].split(",")[0] if "," in emp["date"] else emp["date"]
        st.markdown(f"**Clearance task for {emp['employee_name']} (#{emp['id']})** — {emp_task_date}")
        st.markdown('<span class="tag-clearance">Clearance</span> <span class="tag-overdue">OVERDUE</span>', unsafe_allow_html=True)
        st.markdown("---")

        subtasks = get_subtasks(selected_id)
        for idx, sub in enumerate(subtasks, start=1):
            key = f"{selected_id}_{idx}"
            is_done = st.session_state.subtask_done.get(key, False)
            status_tag = "DONE" if is_done else "PENDING"
            tag_class = "tag-done" if is_done else "tag-pending"
            important_tag = '<span class="tag-important">IMPORTANT</span>' if sub.get("important", True) else ""
            # Escape so HTML never shows as raw text and no tag breaks the layout
            label_esc = html.escape(sub["label"])
            dept_esc = html.escape(sub["department"])
            desc_esc = html.escape(sub["description"])
            assigned_esc = html.escape(sub["assigned_date"])
            expected_esc = html.escape(sub["expected_date"])

            with st.container():
                card_html = (
                    f'<div class="subtask-card">'
                    f'<div class="subtask-header">'
                    f'<span class="subtask-desc">{label_esc}</span>'
                    f'<span>{important_tag}<span class="{tag_class}">{status_tag}</span></span>'
                    f'</div>'
                    f'<div class="subtask-meta">'
                    f'Assigning department: <strong>{dept_esc}</strong><br>'
                    f'Assigned date: {assigned_esc} &nbsp;|&nbsp; Expected completed date: {expected_esc}'
                    f'</div>'
                    f'<div class="subtask-desc">{desc_esc}</div>'
                    f'</div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

                if is_done:
                    saved_comment = st.session_state.subtask_comment.get(key, "")
                    if saved_comment:
                        st.success(f"✅ Done. Comment: {saved_comment}")
                else:
                    st.markdown("**Attachment**")
                    attachment = st.file_uploader(
                        "Upload file",
                        type=["pdf", "doc", "docx", "png", "jpg", "jpeg"],
                        key=f"attach_{key}",
                        label_visibility="collapsed",
                    )
                    if attachment:
                        st.caption(f"📎 {attachment.name}")

                    comment = st.text_area(
                        "*Comment",
                        value=st.session_state.subtask_comment.get(key, ""),
                        key=f"comment_{key}",
                        placeholder="Add your comment (required to mark as done)",
                        height=80,
                    )
                    st.session_state.subtask_comment[key] = comment

                    if st.button("DONE", key=f"done_{key}", type="primary"):
                        if not comment.strip():
                            st.warning("Please add a comment before marking this task as done.")
                        else:
                            st.session_state.subtask_comment[key] = comment
                            st.session_state.subtask_done[key] = True
                            st.rerun()

                st.markdown("---")

        if all_subtasks_done(selected_id):
            st.markdown("---")
            if st.button("✅ Done clearance", type="primary", use_container_width=True, key="btn_done_clearance_main"):
                st.session_state.cleared_profile_ids.add(selected_id)
                st.session_state.current_section = "Deboard employees"
                st.session_state.show_subtasks = False
                st.rerun()


# ─── Header ─────────────────────────────────────────────────────────────────
due_date = (datetime.now() + timedelta(days=1)).strftime("%d/%m/%Y")
st.markdown(f"""
<div class="main-header">
    <span class="company-name">Rhea Healthcare Pvt. Ltd</span>
    <span class="due-date-badge">Due date: {due_date}</span>
</div>
""", unsafe_allow_html=True)
search_query = st.text_input("Search", placeholder="Search employee by ID (e.g. 101779)...", label_visibility="collapsed", key="header_search")

# ─── Sidebar ─────────────────────────────────────────────────────────────────
NAV_OPTIONS = ["Home", "Inbox", "Clearance", "Request", "Archive", "Deboard employees"]
with st.sidebar:
    st.markdown("### 📬 Inbox")
    pending_count = len([t for t in get_clearance_tasks() if t["id"] not in st.session_state.cleared_profile_ids])
    st.markdown(f"**New - {pending_count}**")
    st.markdown("---")
    default_nav_idx = NAV_OPTIONS.index(st.session_state.current_section) if st.session_state.current_section in NAV_OPTIONS else NAV_OPTIONS.index("Clearance")
    nav = st.radio(
        "Navigate",
        NAV_OPTIONS,
        label_visibility="collapsed",
        index=default_nav_idx,
        key="sidebar_nav",
    )
    st.session_state.current_section = nav
    st.markdown("---")
    insight = get_insight_stats()
    st.markdown('<div class="insight-box">', unsafe_allow_html=True)
    st.markdown("**Insight**")
    st.markdown(f"Task completed: **{insight['task_completed']}**")
    st.markdown(f"On time: **{insight['on_time_pct']}%**")
    st.markdown(f"Delayed: **{insight['delayed_pct']}%**")
    st.markdown('</div>', unsafe_allow_html=True)

# ─── Main content: Archive (Cleared) vs Clearance (Inbox) ─────────────────────
all_tasks = get_clearance_tasks()
cleared_ids = st.session_state.cleared_profile_ids

if st.session_state.current_section == "Archive":
    # ─── Cleared / Archive section: list of profiles that completed clearance ─
    st.markdown("## ✅ Cleared – Clearance completed")
    st.caption("Profiles that have completed all clearance tasks.")
    cleared_tasks = [t for t in all_tasks if t["id"] in cleared_ids]
    if not cleared_tasks:
        st.info("No cleared profiles yet. Complete all sub-tasks for a profile and click **Done clearance** to move it here.")
    else:
        for t in cleared_tasks:
            emp = get_employee_detail(t["id"])
            with st.expander(f"✅ {emp['employee_name']} (#{emp['id']}) – Cleared", expanded=False):
                st.markdown(f"""
                <div class="employee-card">
                    <div class="avatar">{emp['initials']}</div>
                    <div class="emp-name">{emp['employee_name']} (#{emp['id']})</div>
                    <div class="emp-field">{emp['company']}</div>
                    <div class="emp-field">{emp['role']}</div>
                    <div class="emp-field">Relieving Date: {emp['relieving_date']}</div>
                    <div class="emp-field">Employee status: <span class="emp-status">{emp['employee_status']}</span></div>
                </div>
                """, unsafe_allow_html=True)
                st.success("All clearance tasks completed for this profile.")
    st.markdown("---")
    st.stop()

# ─── Deboard employees: all deboarded profiles with their comments ───────────
if st.session_state.current_section == "Deboard employees":
    st.markdown("## 👋 Deboard employees")
    st.caption("Employees who have completed clearance. View their profile and task comments.")
    deboarded_tasks = [t for t in all_tasks if t["id"] in cleared_ids]
    if not deboarded_tasks:
        st.info("No deboarded employees yet. Complete all tasks for a profile and click **Done clearance** to add them here.")
    else:
        for t in deboarded_tasks:
            emp = get_employee_detail(t["id"])
            emp_id = t["id"]
            subtasks = get_subtasks(emp_id)
            comments_list = []
            for idx in range(1, len(subtasks) + 1):
                key = f"{emp_id}_{idx}"
                comment = st.session_state.subtask_comment.get(key, "")
                task_label = subtasks[idx - 1]["label"]
                task_desc = subtasks[idx - 1]["description"]
                comments_list.append((task_label, task_desc, comment))
            with st.expander(f"**{emp['employee_name']}** (#{emp_id}) – {emp['role']}", expanded=False):
                st.markdown(f"""
                <div class="employee-card">
                    <div class="avatar">{emp['initials']}</div>
                    <div class="emp-name">{emp['employee_name']} (#{emp['id']})</div>
                    <div class="emp-field">{emp['company']}</div>
                    <div class="emp-field">{emp['role']}</div>
                    <div class="emp-field">Relieving Date: {emp['relieving_date']}</div>
                    <div class="emp-field">Employee status: <span class="emp-status">{emp['employee_status']}</span></div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("**Task comments**")
                for task_label, task_desc, comment in comments_list:
                    st.markdown(f"- **{task_label}** — _{task_desc}_")
                    st.markdown(f"  Comment: {comment if comment else '—'}")
                    st.markdown("")
    st.markdown("---")
    st.stop()

# ─── Clearance (Inbox): search by ID, then list OR single profile view ───────
tasks = [t for t in all_tasks if t["id"] not in cleared_ids]
# Filter by employee ID (or name) when user has searched
if search_query and search_query.strip():
    q = search_query.strip()
    tasks = [t for t in tasks if q in t["id"] or q.lower() in t["employee_name"].lower()]
if not tasks:
    st.info("No matching profiles. Try another employee ID or clear the search.")
    st.stop()

task_options = {t["id"]: t for t in tasks}
if st.session_state.selected_task_id not in task_options and tasks:
    st.session_state.selected_task_id = tasks[0]["id"]
selected_id = st.session_state.selected_task_id

# ─── Search + select profile → show that profile with tasks ───────────────────
st.markdown("**Search by Employee ID** – select a profile to view")
options = list(task_options.keys())
default_idx = options.index(selected_id) if selected_id in options else 0
choice = st.selectbox(
    "Select a profile",
    options=options,
    index=default_idx,
    format_func=lambda x: f"{task_options[x]['employee_name']} (#{x})",
    label_visibility="collapsed",
)
st.session_state.selected_task_id = choice
selected_id = choice
st.markdown("---")
render_profile_detail(selected_id)

st.markdown("---")
st.caption("HR Deboarding Portal – Streamlit replica | Ready for Streamlit Cloud")
