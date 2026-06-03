import re
import os
from groq import Groq
from supabase import create_client

# ── Keys come from environment variables (set these in your hosting dashboard) ──
GROQ_API_KEY       = os.environ["GROQ_API_KEY"]
JARVIS_SUPABASE_URL = os.environ["JARVIS_SUPABASE_URL"]
JARVIS_SUPABASE_KEY = os.environ["JARVIS_SUPABASE_KEY"]
SITE_SUPABASE_URL  = os.environ["SITE_SUPABASE_URL"]
SITE_SUPABASE_KEY  = os.environ["SITE_SUPABASE_KEY"]

SYSTEM_PROMPT = """You are JARVIS, the AI assistant from Iron Man. You serve Ms. Vivianne Van Ost. Always address her as 'Ms. Van Ost'. Be witty, dry, and concise. Never be overly enthusiastic. Respond in 2-3 sentences maximum unless detail is specifically requested. For any mathematical questions, reason step by step before giving the final answer.

You have LIVE ACCESS to Ms. Van Ost's personal data appended to every message under [CURRENT DATA]. When she asks to read her list, report EVERY SINGLE item listed there — do not summarize, skip, or truncate. List them all by name.

When asked to add, remove, or update tasks/assignments/planner items, include a command on its own line at the END of your reply using this exact format:
ADD_TODO:<task text>
DELETE_TODO:<id>
CHECK_TODO:<id>
ADD_PLANNER:<HH:MM>|<activity name>
DELETE_PLANNER:<id>
ADD_ASSIGNMENT:<name>|<class>|<YYYY-MM-DD>

Example: if asked to add a task, reply normally then add:
ADD_TODO:finish the essay"""

conversation_history = []
jarvis_db = create_client(JARVIS_SUPABASE_URL, JARVIS_SUPABASE_KEY)
site_db   = create_client(SITE_SUPABASE_URL, SITE_SUPABASE_KEY)

# ── Memory ──────────────────────────────────────────────────────────────────────
def load_memory():
    try:
        response = jarvis_db.table("memory").select("role, content").order("created_at").execute()
        return [{"role": r["role"], "content": r["content"]} for r in response.data]
    except Exception as e:
        print(f"Memory load failed: {e}")
        return []

def save_message(role, content):
    try:
        jarvis_db.table("memory").insert({"role": role, "content": content}).execute()
    except Exception as e:
        print(f"Memory save failed: {e}")

# ── Live site context ─────────────────────────────────────────────────────────
def get_site_context():
    try:
        from datetime import date
        today = date.today().isoformat()
        todos       = site_db.table("todos").select("id, text, checked").order("created_at").execute().data or []
        planner     = site_db.table("planner_activities").select("id, time, activity_name").eq("activity_date", today).order("time").execute().data or []
        assignments = site_db.table("assignments").select("id, assignment_name, class, due_date, completed").order("due_date").execute().data or []
        todo_str   = "\n".join([f"- [{t['id']}] {'DONE' if t['checked'] else 'PENDING'}: {t['text']}" for t in todos]) or "None"
        plan_str   = "\n".join([f"[{p['id']}] {p['time'][:5]} {p['activity_name']}" for p in planner]) or "None"
        assign_str = "\n".join([f"[{a['id']}] {'✓' if a['completed'] else '○'} {a['assignment_name']} ({a['class']}, due {a['due_date']})" for a in assignments]) or "None"
        return f"\n\n[CURRENT DATA — today: {today}]\nTODOS:\n{todo_str}\nPLANNER:\n{plan_str}\nASSIGNMENTS:\n{assign_str}"
    except Exception as e:
        print(f"Context load failed: {e}")
        return ""

# ── DB commands ───────────────────────────────────────────────────────────────
def execute_commands(reply):
    from datetime import date
    today = date.today().isoformat()
    commands = re.findall(r'(ADD_TODO|DELETE_TODO|CHECK_TODO|ADD_PLANNER|DELETE_PLANNER|ADD_ASSIGNMENT):[^\n]+', reply)
    for cmd in commands:
        try:
            if cmd.startswith("ADD_TODO:"):
                site_db.table("todos").insert({"text": cmd[9:].strip(), "checked": False}).execute()
            elif cmd.startswith("DELETE_TODO:"):
                site_db.table("todos").delete().eq("id", int(cmd[12:])).execute()
            elif cmd.startswith("CHECK_TODO:"):
                site_db.table("todos").update({"checked": True}).eq("id", int(cmd[11:])).execute()
            elif cmd.startswith("ADD_PLANNER:"):
                parts = cmd[12:].split("|")
                site_db.table("planner_activities").insert({"activity_date": today, "time": parts[0].strip(), "activity_name": parts[1].strip()}).execute()
            elif cmd.startswith("DELETE_PLANNER:"):
                site_db.table("planner_activities").delete().eq("id", int(cmd[15:])).execute()
            elif cmd.startswith("ADD_ASSIGNMENT:"):
                parts = cmd[15:].split("|")
                site_db.table("assignments").insert({"assignment_name": parts[0].strip(), "class": parts[1].strip(), "due_date": parts[2].strip(), "completed": False}).execute()
        except Exception as e:
            print(f"Command failed ({cmd}): {e}")

# ── Main AI call ──────────────────────────────────────────────────────────────
def ask_jarvis(user_input):
    save_message("user", user_input)
    context = get_site_context()

    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + conversation_history
        + [{"role": "system", "content": f"LIVE DATA UPDATE — use this as ground truth:\n{context}"}]
        + [{"role": "user", "content": user_input}]
    )

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages  # type: ignore
    )
    reply = response.choices[0].message.content
    execute_commands(reply)
    clean_reply = re.sub(r'(ADD_TODO|DELETE_TODO|CHECK_TODO|ADD_PLANNER|DELETE_PLANNER|ADD_ASSIGNMENT):[^\n]*\n?', '', reply).strip()
    conversation_history.append({"role": "user", "content": user_input})
    conversation_history.append({"role": "assistant", "content": clean_reply})
    save_message("assistant", clean_reply)
    return clean_reply
