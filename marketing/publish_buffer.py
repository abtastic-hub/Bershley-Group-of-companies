#!/usr/bin/env python3
"""Queue one factual daily post on eligible business channels in Buffer."""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from generate_package import ROOT, load_listings, select_featured_listings

API_URL = "https://api.buffer.com"
STATE_FILE = ROOT / "marketing" / "published.json"


def graphql(api_key: str, query: str) -> dict:
    request = urllib.request.Request(
        API_URL,
        data=json.dumps({"query": query}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Buffer API returned HTTP {error.code}.") from None
    except urllib.error.URLError:
        raise RuntimeError("Buffer API could not be reached.") from None
    if result.get("errors"):
        messages = [str(error.get("message", "Unknown GraphQL error")) for error in result["errors"]]
        raise RuntimeError("Buffer API GraphQL error: " + "; ".join(messages))
    return result.get("data", {})


def gql_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def eligible(channel: dict) -> bool:
    service = str(channel.get("service", "")).lower()
    kind = str(channel.get("type", "")).lower()
    if service == "facebook":
        return kind in {"page", "facebook_page", "group", "facebook_group"}
    if service == "linkedin":
        return kind in {"organization", "company", "page", "linkedin_page"}
    # Image/video assets are required for Instagram, TikTok, and Shorts. X was
    # not part of the selected channel plan, so neither is queued automatically.
    return False


def build_post(listings: list[dict[str, str]], service: str, today: dt.date) -> str:
    if service == "linkedin":
        return (
            "WHEN EVERY OPPORTUNITY MATTERS.\n\n"
            "Picture a teacher staying late to prepare tomorrow’s lessons, then checking vacancies on the ride home and weighing every expense. "
            "Across town, a school is searching for the right person to support its learners.\n\n"
            "With South Africa’s official unemployment rate at 33.7% in Q3 2026 (Stats SA), finding a clear path to a genuine opportunity can feel heavy. "
            "Bershley brings education vacancies and application details together, helping schools share roles and educators find the information they need to apply.\n\n"
            "🏫 Hiring? Submit your vacancy: https://bershleygroup.online/schools.html\n"
            "📚 Looking for a role? Browse vacancies: https://bershleygroup.online/vacancies.html\n\n"
            "Bershley Group | Helping South African education opportunities get found."
        )
    picks = select_featured_listings(listings)
    if picks:
        rows = []
        for index, item in enumerate(picks):
            employer = item.get("school") or item.get("employer") or "Employer not stated"
            category = " [Departmental Head]" if index >= 10 else ""
            row = f"{index + 1}.{category} {item['title']} — {employer}; closes {item['_close']}"
            rows.append(row)
        teaching_count = min(10, len(picks))
        head_count = max(0, len(picks) - teaching_count)
        opening = f"South African teaching vacancies across multiple subjects: {teaching_count} teaching posts plus up to {head_count} Departmental Head posts."
        body = "\n".join(rows)
    else:
        opening = "Schools and education employers can list teaching and education support vacancies with Bershley for free."
        body = "Share accurate role details, application instructions, and a closing date so South African candidates can find the opportunity."
    tag = "facebook"
    link = f"https://bershleygroup.online/vacancies.html?utm_source={tag}&utm_medium=social&utm_campaign=daily_{today.isoformat()}"
    return f"{opening}\n\n{body}\n\nView roles and application details on Bershley: {link}\n\nConfirm vacancy details and deadlines with the employer."


def read_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def main() -> int:
    api_key = os.environ.get("BUFFER_API_KEY", "").strip()
    if not api_key:
        print("BUFFER_API_KEY is not configured; prepared the content package only.")
        return 0

    today = dt.datetime.now().astimezone().date()
    day_key = today.isoformat()
    state = read_state()
    state.setdefault(day_key, {})
    account = graphql(api_key, "query { account { organizations { id name } } }").get("account", {})
    organizations = account.get("organizations", [])
    if len(organizations) != 1:
        print(f"Expected one Buffer organization; found {len(organizations)}. No posts were queued.")
        return 1

    organization = organizations[0]
    organization_id = organization["id"]
    channel_query = (
        "query { channels(input: { organizationId: " + gql_string(organization_id) +
        " }) { id name displayName service type isQueuePaused hasActiveMemberDevice } }"
    )
    channels = graphql(api_key, channel_query).get("channels", [])
    listings = load_listings(today)
    queued = 0
    for channel in channels:
        if not eligible(channel) or channel.get("isQueuePaused"):
            continue
        channel_id = channel["id"]
        if state[day_key].get(channel_id):
            print(f"Already queued for {channel.get('name', channel_id)} today; skipping duplicate.")
            continue
        service = str(channel.get("service", "")).lower()
        kind = str(channel.get("type", "")).lower()
        is_facebook_group = service == "facebook" and kind in {"group", "facebook_group"}
        if is_facebook_group and not channel.get("hasActiveMemberDevice"):
            print(
                f"Skipping Facebook group {channel.get('name', channel_id)}: "
                "enable Buffer mobile notifications to schedule its reminder."
            )
            continue
        text = build_post(listings, service, today)
        metadata = ", metadata: { facebook: { type: post } }" if service == "facebook" else ""
        scheduling_type = "notification" if is_facebook_group else "automatic"
        mutation = (
            "mutation { createPost(input: { text: " + gql_string(text) +
            ", channelId: " + gql_string(channel_id) +
            f", schedulingType: {scheduling_type}, mode: addToQueue" + metadata + " }) { "
            "... on PostActionSuccess { __typename post { id } } "
            "... on MutationError { __typename message } } }"
        )
        try:
            result = graphql(api_key, mutation).get("createPost", {})
            post = result.get("post") or {}
            if not post.get("id"):
                message = result.get("message")
                response_type = result.get("__typename", "unknown response type")
                if message:
                    raise RuntimeError(f"Buffer rejected the post ({response_type}): {message}")
                raise RuntimeError(f"Buffer did not return a post ID ({response_type}).")
            state[day_key][channel_id] = post["id"]
            STATE_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            print(f"Queued a Bershley post for {channel.get('name', channel_id)}.")
            queued += 1
        except RuntimeError as error:
            print(f"Could not queue a post for {channel.get('name', channel_id)}: {error}", file=sys.stderr)
            return 1
    print(f"Queued {queued} post(s) through Buffer.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
