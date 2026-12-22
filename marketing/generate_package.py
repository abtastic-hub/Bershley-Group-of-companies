#!/usr/bin/env python3
"""Build a factual, dated multi-channel marketing package from live site listings."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTBOX = ROOT / "marketing" / "outbox"
FIELD = re.compile(r'(?<![\w$])([A-Za-z_$][\w$]*)\s*:\s*"((?:\\.|[^"\\])*)"')


def unescape(value: str) -> str:
    try:
        return json.loads('"' + value + '"')
    except json.JSONDecodeError:
        return value.replace(r"\n", " ").replace(r'\"', '"').replace(r"\\", "\\")


def load_listings(today: dt.date) -> list[dict[str, str]]:
    listings: list[dict[str, str]] = []
    for filename in ("vacancies.js", "ea_vacancies.js"):
        path = ROOT / filename
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not re.match(r"^\s*\{\s*title\s*:", line):
                continue
            record = {key: unescape(value) for key, value in FIELD.findall(line)}
            closing = record.get("closing", "").strip()
            try:
                close_date = dt.date.fromisoformat(closing) if closing else None
            except ValueError:
                continue
            if not close_date or close_date <= today or not record.get("title") or not record.get("url"):
                continue
            if not record["url"].startswith(("https://", "http://")):
                continue
            record["_close"] = close_date.isoformat()
            record["_source_file"] = filename
            listings.append(record)
    # Keep one copy when teacher and EA source files repeat the same advert.
    unique: dict[str, dict[str, str]] = {}
    for item in sorted(listings, key=lambda row: (row["_close"], row["title"].casefold())):
        employer = item.get("school") or item.get("employer") or ""
        key = re.sub(r"[^a-z0-9]+", " ", f"{employer} {item['title']}".casefold()).strip()
        unique.setdefault(key or item["url"], item)
    return list(unique.values())


def markdown_escape(value: str) -> str:
    return " ".join(value.replace("|", "\\|").split())


def bershley_vacancy_page(item: dict[str, str]) -> str:
    if item.get("_source_file") == "ea_vacancies.js":
        return "https://bershleygroup.online/ea.html"
    return "https://bershleygroup.online/vacancies.html"


def _is_departmental_head(item: dict[str, str]) -> bool:
    text = " ".join(item.get(key, "") for key in ("title", "subject", "type"))
    return bool(re.search(r"\bdepartmental\s+head\b", text, re.IGNORECASE))


def _is_classroom_role(item: dict[str, str]) -> bool:
    title = item.get("title", "")
    text = " ".join(item.get(key, "") for key in ("title", "subject", "phase", "type"))
    if _is_departmental_head(item):
        return False
    if re.search(r"\b(deputy|principal|head\s+of|headmaster|headmistress|coach|intern|internship|admissions|driver|secretary|therapist|psychologist|nurse)\b", text, re.IGNORECASE):
        return False
    return bool(re.search(r"\b(teacher|educator|teaching)\b", title, re.IGNORECASE))


def _subject_tokens(item: dict[str, str]) -> set[str]:
    value = item.get("subject", "") or item.get("title", "")
    parts = re.split(r"[,|;/&]+", value.casefold())
    ignored = {"teacher", "educator", "teaching", "grade", "grades", "phase", "post", "all subjects"}
    return {" ".join(part.split()) for part in parts if part.strip() and part.strip() not in ignored}


def select_featured_listings(listings: list[dict[str, str]], classroom_count: int = 10, head_count: int = 2) -> list[dict[str, str]]:
    """Pick varied classroom roles first, then up to two explicit DH adverts."""
    ordered = sorted(listings, key=lambda row: (row["_close"], row["title"].casefold()))
    classroom = [item for item in ordered if _is_classroom_role(item)]
    heads = [item for item in ordered if _is_departmental_head(item)]

    selected: list[dict[str, str]] = []
    covered_subjects: set[str] = set()
    while classroom and len(selected) < classroom_count:
        best = max(
            classroom,
            key=lambda item: (
                len(_subject_tokens(item) - covered_subjects),
                -len(item["_close"]),
                item["title"].casefold(),
            ),
        )
        selected.append(best)
        covered_subjects.update(_subject_tokens(best))
        classroom.remove(best)

    selected_heads: list[dict[str, str]] = []
    while heads and len(selected_heads) < head_count:
        best = max(
            heads,
            key=lambda item: (
                len(_subject_tokens(item) - covered_subjects),
                -len(item["_close"]),
                item["title"].casefold(),
            ),
        )
        selected_heads.append(best)
        covered_subjects.update(_subject_tokens(best))
        heads.remove(best)
    return selected + selected_heads


def render(today: dt.date, listings: list[dict[str, str]]) -> str:
    picks = select_featured_listings(listings)
    date_text = f"{today.day} {today.strftime('%B %Y')}"
    lines = [
        f"# Bershley daily content package — {date_text}",
        "",
        "**Goals:** grow qualified applicant visits, attract schools/employers, and increase applicant contact and opt-in alerts.",
        "",
        "**Publishing check:** vacancy details below come from the current Bershley listing files. Recheck every original advert immediately before posting; remove a role after its closing date.",
        "",
    ]
    if not picks:
        lines += [
            "No dated, unexpired vacancy was available in the listing files at generation time. Use the evergreen content below; do not invent vacancies or deadlines.",
            "",
        ]
    else:
        lines += ["## Vacancy picks", ""]
        for item in picks:
            employer = item.get("school") or item.get("employer") or "Employer not stated"
            area = item.get("area") or item.get("addr") or "Location not stated"
            lines.append(f'- **{markdown_escape(item["title"])}** — {markdown_escape(employer)}; {markdown_escape(area)}; listed close {item["_close"]}. [View on Bershley]({bershley_vacancy_page(item)})')
        lines += ["", "## Facebook", "", f"Looking for an education role? Bershley has {len(picks)} dated listings across several subjects. Open each vacancy on Bershley for details and application instructions, and confirm details with the employer.", ""]
        lines += [f'- {markdown_escape(item["title"])} — {markdown_escape(item.get("school") or item.get("employer") or "Employer not stated")}; closes {item["_close"]}: {bershley_vacancy_page(item)}' for item in picks]
        featured_text = "; ".join(
            f"{markdown_escape(item['title'])} ({markdown_escape(item.get('school') or item.get('employer') or 'employer not stated')}, closes {item['_close']})"
            for item in picks[:3]
        )
        lines += ["", "Browse all current posts: https://bershleygroup.online/vacancies.html", "", "## Instagram", "", f"Education roles listed on Bershley: {featured_text}. Tap through to Bershley's vacancy page for details and application instructions, and confirm the deadline with the employer. Browse more roles at bershleygroup.online/vacancies.html #TeacherJobs #EducationJobs #SouthAfricaJobs", ""]
        lines += ["## Short-form video script", "", "**Opening:** Education roles listed to close soon — check the dates.  ", f"**Voice-over:** Current Bershley listings include {featured_text}. Visit Bershley's vacancy page for the full listing and application instructions. Confirm the deadline with the employer before applying.  ", "**End card:** Find current posts at bershleygroup.online/vacancies.html", ""]
    lines += [
        "## LinkedIn — school and employer acquisition",
        "",
        "Schools and education employers can list vacancies with Bershley Group for free. Share the role, closing date, and application instructions so candidates can find the original advert and apply directly: https://bershleygroup.online/schools.html",
        "",
        "## Opt-in email digest",
        "",
        "**Subject:** This week’s teaching and education support opportunities",
        "",
        "Use the Bershley vacancy-page links above for opted-in subscribers only. Recheck deadlines before sending and include the email provider’s unsubscribe link.",
        "",
        "## Opt-in WhatsApp alert",
        "",
        "Share the Bershley vacancy page with people who opted in to Bershley alerts and provide the configured STOP/opt-out instructions. Never send to non-subscribers.",
        "",
        "## Evergreen content fallback",
        "",
        "Before applying, check the Bershley vacancy listing for the required qualifications, documents, application method, and deadline. Confirm details with the employer and never pay a fee to apply through Bershley.",
        "",
        "## School conversion call to action",
        "",
        "Need to fill a teaching or support role? Submit the vacancy through https://bershleygroup.online/schools.html. Include accurate contact details and a clear closing date.",
        "",
        "## Measurement checklist",
        "",
        "- Add channel-specific UTM parameters to links when the tracking setup is connected.",
        "- Record reach, saves, shares, and link clicks by platform.",
        "- Record employer submission visits and completed forms.",
        "- Track alert opt-ins, clicks, unsubscribes, and WhatsApp STOP replies.",
        "",
        "## Publishing status",
        "",
        "Content generated locally. Public social, email, and WhatsApp delivery requires the channel account connections and publishing integrations to be configured.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Override the local generation date (YYYY-MM-DD).")
    args = parser.parse_args()
    today = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now().astimezone().date()
    OUTBOX.mkdir(parents=True, exist_ok=True)
    path = OUTBOX / f"{today.isoformat()}.md"
    path.write_text(render(today, load_listings(today)), encoding="utf-8")
    print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
