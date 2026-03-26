#!/usr/bin/env python3
"""Reads the investor CRM markdown files and generates data.json for the static app."""
import json, os, glob, yaml, datetime

INVESTORS_DIR = os.path.expanduser("~/.openclaw/workspace/investors")
WORKSPACE_DIR = os.path.expanduser("~/.openclaw/workspace")
OUTPUT_DIR = os.path.expanduser("~/.openclaw/workspace/apps/mission-control-static/public/data")

def parse_yaml_front(text):
    """Parse YAML frontmatter or plain YAML from a file."""
    try:
        text = text.strip()
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 2:
                text = parts[1] if len(parts) == 2 else parts[1]
        return yaml.safe_load(text) or {}
    except:
        return {}

def read_file(path):
    try:
        with open(path) as f:
            return f.read()
    except:
        return ""

def get_entities(entity_type):
    base = os.path.join(INVESTORS_DIR, entity_type)
    if not os.path.exists(base):
        return []
    entities = []
    for slug in os.listdir(base):
        d = os.path.join(base, slug)
        if not os.path.isdir(d):
            continue
        meta = parse_yaml_front(read_file(os.path.join(d, "meta.yaml")))
        summary = read_file(os.path.join(d, "materialized", "summary.md"))
        emails = read_file(os.path.join(d, "emails", "history.md"))
        meta["slug"] = slug
        meta["summary_md"] = summary
        meta["emails_md"] = emails
        entities.append(meta)
    return entities

def get_skills():
    skills_dir = os.path.join(WORKSPACE_DIR, "skills")
    skills = []
    if not os.path.exists(skills_dir):
        return skills
    for name in os.listdir(skills_dir):
        d = os.path.join(skills_dir, name)
        if not os.path.isdir(d):
            continue
        skill_md = read_file(os.path.join(d, "SKILL.md"))
        desc = ""
        for line in skill_md.split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                desc = line[:120]
                break
        skills.append({"slug": name, "name": name.replace("-", " ").title(), "description": desc})
    return skills

def get_memory_entries():
    mem_dir = os.path.join(WORKSPACE_DIR, "memory")
    entries = []
    if not os.path.exists(mem_dir):
        return entries
    for fname in sorted(os.listdir(mem_dir), reverse=True)[:10]:
        if fname.endswith(".md"):
            content = read_file(os.path.join(mem_dir, fname))
            preview = " ".join(content.split()[:30]) + "..."
            entries.append({"filename": fname, "preview": preview, "content": content[:3000]})
    return entries

# Build data
data = {
    "generated": datetime.datetime.now().isoformat(),
    "raise": {
        "display_name": "Candosa Growth Round 2026",
        "target_amount": 150000000,
        "soft_circled": 80000000,
        "currency": "USD",
        "lead_target": "General Atlantic",
        "status": "soft-circle"
    },
    "funds": get_entities("funds"),
    "contacts": get_entities("contacts"),
    "deals": get_entities("deals"),
    "skills": get_skills(),
    "memory": get_memory_entries(),
    "crons": [
        {"name": "Inbox Check", "schedule": "Every 30min", "status": "ok", "channel": "#📬-inbox"},
        {"name": "AI & Market Research", "schedule": "2:30am ET", "status": "ok", "channel": "#🌅-morning-brief"},
        {"name": "Investor CRM Refresh", "schedule": "1:00am ET", "status": "ok", "channel": "Silent"},
        {"name": "Memory Maintenance", "schedule": "3:30am ET", "status": "ok", "channel": "Silent"},
        {"name": "Health Check", "schedule": "4:00am ET", "status": "ok", "channel": "#⚙️-ops-log"},
        {"name": "Self-Update", "schedule": "2:00am ET", "status": "ok", "channel": "#⚙️-ops-log"},
        {"name": "Competitor Watch", "schedule": "Mon 3am", "status": "ok", "channel": "#👁-competitor-watch"},
        {"name": "Investor Pulse", "schedule": "Wed 3am", "status": "ok", "channel": "#💰-investor-pulse"},
        {"name": "EU Regulatory", "schedule": "Thu 3am", "status": "ok", "channel": "#📡-eu-regulatory"},
        {"name": "Deal Scout", "schedule": "Tue 3am", "status": "ok", "channel": "#🔬-deal-scout"},
        {"name": "Due Diligence", "schedule": "Fri 3am", "status": "ok", "channel": "#🔍-due-diligence"},
        {"name": "KPI Snapshot", "schedule": "Mon 7am", "status": "ok", "channel": "#📊-kpi-snapshot"},
        {"name": "Meeting Brief", "schedule": "6:00am ET", "status": "error", "channel": "#🌅-morning-brief"},
        {"name": "WhatsApp Brief", "schedule": "8:00am ET", "status": "error", "channel": "WhatsApp"},
        {"name": "GitHub Backup", "schedule": "3:00am ET", "status": "ok", "channel": "Silent"},
    ]
}

os.makedirs(OUTPUT_DIR, exist_ok=True)
out_path = os.path.join(OUTPUT_DIR, "data.json")
with open(out_path, "w") as f:
    json.dump(data, f, indent=2, default=str)
print(f"Generated {out_path} ({os.path.getsize(out_path)} bytes)")
print(f"  Funds: {len(data['funds'])}, Contacts: {len(data['contacts'])}, Deals: {len(data['deals'])}")
print(f"  Skills: {len(data['skills'])}, Memory entries: {len(data['memory'])}")
