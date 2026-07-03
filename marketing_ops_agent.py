import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from datetime import date, timedelta

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

TARGET_KEYWORDS = [
    "AI agent authorization",
    "MCP security",
    "agent credential vaulting",
    "AI agent governance",
    "purpose-based access control",
    "agent audit logs",
]

CONTENT_FORMATS = [
    "LinkedIn post",
    "Technical blog draft",
    "X/Twitter thread",
    "Newsletter section",
    "GitHub discussion post",
    "Landing page experiment",
    "Case study outline",
]

URGENCY_SCORE = {
    "Low": 10,
    "Medium": 25,
    "High": 40,
    "Critical": 55,
}

COMPANY_TYPE_SCORE = {
    "AI startup": 25,
    "SaaS": 20,
    "Healthcare": 30,
    "Fintech": 35,
    "Indie developer": 8,
}

ROLE_SCORE = {
    "CISO": 35,
    "Security Lead": 30,
    "CTO": 28,
    "Head of Engineering": 22,
    "Founder": 15,
}

PAIN_KEYWORDS = {
    "credential": 20,
    "audit": 20,
    "compliance": 25,
    "approval": 15,
    "github": 12,
    "gmail": 10,
    "slack": 10,
    "patient": 20,
    "internal": 15,
}


def load_market_signals():
    with open(DATA_DIR / "market_signals.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_leads():
    with open(DATA_DIR / "leads.csv", "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def analyze_market_signals(signals):
    topic_counter = Counter()
    source_counter = Counter()
    intent_counter = Counter()
    topic_engagement = defaultdict(int)
    pain_points = []

    for signal in signals:
        topic = signal["topic"]
        topic_counter[topic] += 1
        source_counter[signal["source"]] += 1
        intent_counter[signal["intent"]] += 1
        topic_engagement[topic] += int(signal["engagement"])
        pain_points.append(extract_pain_point(signal["text"]))

    ranked_topics = sorted(topic_engagement.items(), key=lambda x: x[1], reverse=True)
    return {
        "ranked_topics": ranked_topics,
        "sources": source_counter.most_common(),
        "intents": intent_counter.most_common(),
        "pain_points": pain_points,
    }


def extract_pain_point(text):
    lowered = text.lower()
    if "credential" in lowered or "api key" in lowered:
        return "Credential exposure risk"
    if "approval" in lowered or "write access" in lowered:
        return "Unsafe write actions"
    if "oauth" in lowered or "scopes" in lowered:
        return "Overly broad OAuth scopes"
    if "audit" in lowered:
        return "Limited auditability"
    if "authorization" in lowered or "scoped" in lowered:
        return "Weak task-level authorization"
    return "General agent governance concern"


def score_lead(lead):
    score = 0
    score += URGENCY_SCORE.get(lead["urgency"], 0)
    score += COMPANY_TYPE_SCORE.get(lead["company_type"], 0)
    score += ROLE_SCORE.get(lead["role"], 0)

    employees = int(lead["employees"])
    if employees >= 500:
        score += 25
    elif employees >= 100:
        score += 15
    elif employees >= 20:
        score += 10

    pain = lead["pain_point"].lower()
    for keyword, value in PAIN_KEYWORDS.items():
        if keyword in pain:
            score += value

    if score >= 120:
        segment = "Enterprise high-priority"
        action = "Route to founder/enterprise sales within 24h"
    elif score >= 85:
        segment = "Qualified startup/team"
        action = "Send personalized demo email"
    elif score >= 50:
        segment = "Nurture lead"
        action = "Add to newsletter and invite to technical demo"
    else:
        segment = "Developer/free user"
        action = "Send self-serve onboarding resources"

    return score, segment, action


def generate_content_calendar(analysis):
    top_topics = [topic for topic, _ in analysis["ranked_topics"]]
    rows = []
    today = date.today()
    for i in range(7):
        topic = top_topics[i % len(top_topics)]
        keyword = TARGET_KEYWORDS[i % len(TARGET_KEYWORDS)]
        fmt = CONTENT_FORMATS[i % len(CONTENT_FORMATS)]
        rows.append({
            "date": str(today + timedelta(days=i)),
            "format": fmt,
            "topic": topic,
            "keyword": keyword,
            "angle": create_content_angle(topic),
        })
    return rows


def create_content_angle(topic):
    angles = {
        "MCP security": "Explain why MCP tools need task-level authorization before production usage.",
        "AI agent governance": "Show how companies can let agents act without losing control.",
        "Agent credential risk": "Explain why agents should never directly hold API keys or OAuth tokens.",
        "AI coding agents": "Position approval workflows as a safety layer for GitHub and shell actions.",
        "OAuth for agents": "Compare traditional OAuth scopes with purpose-based authorization.",
    }
    return angles.get(topic, "Connect the topic to safe AI agent deployment and auditability.")


def write_lead_scores(leads):
    output_path = OUTPUT_DIR / "lead_scores.csv"
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        fieldnames = list(leads[0].keys()) + ["score", "segment", "recommended_action"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            score, segment, action = score_lead(lead)
            row = dict(lead)
            row.update({"score": score, "segment": segment, "recommended_action": action})
            writer.writerow(row)
    return output_path


def write_content_calendar(rows):
    output_path = OUTPUT_DIR / "content_calendar.csv"
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        fieldnames = ["date", "format", "topic", "keyword", "angle"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def write_report(analysis, leads, content_calendar):
    scored = []
    for lead in leads:
        score, segment, action = score_lead(lead)
        scored.append((score, lead, segment, action))
    scored.sort(reverse=True, key=lambda x: x[0])

    lines = []
    lines.append("# Weekly AI Marketing Operations Report")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append("This PoC analyzes market signals, identifies customer pain points, scores inbound leads, and recommends marketing actions for a Clawvisor-like AI agent security product.")
    lines.append("")
    lines.append("## Top Market Topics")
    for topic, engagement in analysis["ranked_topics"]:
        lines.append(f"- **{topic}** — engagement score: {engagement}")
    lines.append("")
    lines.append("## Detected Pain Points")
    for pain, count in Counter(analysis["pain_points"]).most_common():
        lines.append(f"- {pain}: {count} signal(s)")
    lines.append("")
    lines.append("## Top Leads")
    for score, lead, segment, action in scored:
        lines.append(f"- **{lead['company']}** ({lead['role']}, {lead['company_type']}) — Score: {score} — {segment}. Action: {action}.")
    lines.append("")
    lines.append("## 7-Day Content Plan")
    for item in content_calendar:
        lines.append(f"- **{item['date']}** — {item['format']}: {item['topic']} — {item['angle']}")
    lines.append("")
    lines.append("## Recommended Next Actions")
    lines.append("1. Prioritize enterprise leads with compliance, audit, and credential-risk pain points.")
    lines.append("2. Publish technical content around MCP security, OAuth limitations, and purpose-based authorization.")
    lines.append("3. Use GitHub and LinkedIn as the primary developer-trust and B2B awareness channels.")
    lines.append("4. Convert high-priority leads into demo calls within 24 hours.")

    output_path = OUTPUT_DIR / "weekly_marketing_report.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def main():
    signals = load_market_signals()
    leads = load_leads()
    analysis = analyze_market_signals(signals)
    content_calendar = generate_content_calendar(analysis)

    lead_path = write_lead_scores(leads)
    calendar_path = write_content_calendar(content_calendar)
    report_path = write_report(analysis, leads, content_calendar)

    print("AI Marketing Operations Agent PoC completed.")
    print(f"Report: {report_path}")
    print(f"Content calendar: {calendar_path}")
    print(f"Lead scores: {lead_path}")


if __name__ == "__main__":
    main()
