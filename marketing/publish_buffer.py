#!/usr/bin/env python3
"""Publish a verified daily vacancy roundup to connected Buffer channels."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from generate_package import ROOT, _is_departmental_head, load_listings, select_featured_listings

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
        # Publish to Bershley's own Page. Do not publish directly to groups
        # that Bershley does not own or administer.
        return kind in {"page", "facebook_page"}
    if service == "linkedin":
        return kind in {"profile", "user", "linkedin_profile", "organization", "company", "page", "linkedin_page"}
    if service == "twitter":
        return kind in {"profile", "account", "twitter_profile"}
    return False


def domestic_listings(listings: list[dict[str, str]]) -> list[dict[str, str]]:
    """Exclude known non-South-African locations from the daily roundup."""
    outside_south_africa = re.compile(r"\b(mauritius|namibia|botswana|lesotho|eswatini|zimbabwe)\b", re.I)
    return [
        item for item in listings
        if not outside_south_africa.search(" ".join(item.get(key, "") for key in ("area", "addr", "school", "employer")))
    ]


def listing_line(item: dict[str, str], number: int, head: bool) -> str:
    employer = item.get("school") or item.get("employer") or "Employer not stated"
    place = item.get("area") or item.get("addr") or "South Africa"
    label = "Departmental Head: " if head else ""
    return f"{number}. {label}{item['title']} — {employer} ({place}); closes {item['_close']}"


def build_post(listings: list[dict[str, str]], service: str, today: dt.date) -> tuple[str, str]:
    picks = select_featured_listings(domestic_listings(listings))
    head_indexes = {index for index, item in enumerate(picks) if _is_departmental_head(item)}
    head_count = len(head_indexes)
    teacher_count = len(picks) - head_count
    if picks:
        rows = [listing_line(item, index + 1, index in head_indexes) for index, item in enumerate(picks)]
        opening = f"{len(picks)} current education vacancies listed on Bershley across South Africa: "
        if head_count:
            opening += f"{teacher_count} teaching roles and {head_count} Departmental Head roles."
        else:
            opening += "across several phases and subjects."
        details = "\n".join(rows)
    else:
        opening = "No current, unexpired teaching vacancies are available in today's Bershley listing data."
        details = "Check the site for new opportunities and confirm each advert with the employer."

    link = f"https://bershleygroup.online/vacancies.html?utm_source={service}&utm_medium=social&utm_campaign=daily_{today.isoformat()}"
    tail = f"\n\nBrowse all current roles on Bershley: {link}\nConfirm each vacancy and closing date with the employer."
    if service == "twitter":
        # Keep each X reply below the standard character limit while listing
        # the selected vacancies instead of putting a long list in one post.
        intro = f"{opening}\nCurrent roles and closing dates: {link} #TeacherJobsSA #EducationJobs"
        thread = [intro]
        chunk = ""
        for index, item in enumerate(picks):
            employer = (item.get("school") or item.get("employer") or "Employer not stated")[:40]
            title = item["title"][:120]
            label = "Departmental Head: " if index in head_indexes else ""
            line = f"{label}{title} — {employer}; closes {item['_close']}"
            if chunk and len(chunk) + len(line) + 1 > 250:
                thread.append(chunk)
                chunk = line
            else:
                chunk = f"{chunk}\n{line}" if chunk else line
        if chunk:
            thread.append(chunk)
        if not rows:
            thread.append(details)
        return intro, json.dumps(thread, ensure_ascii=False)

    text = f"{opening}\n\n{details}{tail}"
    return text, ""


def read_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def main() -> int:
    api_key = os.environ.get("BUFFER_API_KEY", "").strip()
    if not api_key:
        print("BUFFER_API_KEY is required for daily publishing. Add it as a GitHub Actions repository secret; no posts were published.", file=sys.stderr)
        return 1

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
        " }) { id name displayName service type isQueuePaused isDisconnected isLocked } }"
    )
    channels = graphql(api_key, channel_query).get("channels", [])
    listings = load_listings(today)
    queued = 0
    for channel in channels:
        if not eligible(channel) or channel.get("isQueuePaused") or channel.get("isDisconnected") or channel.get("isLocked"):
            continue
        channel_id = channel["id"]
        if state[day_key].get(channel_id):
            print(f"Already queued for {channel.get('name', channel_id)} today; skipping duplicate.")
            continue
        service = str(channel.get("service", "")).lower()
        text, thread_json = build_post(listings, service, today)
        metadata = ", metadata: { facebook: { type: post } }" if service == "facebook" else ""
        if service == "twitter" and thread_json:
            thread = json.loads(thread_json)
            thread_entries = " ".join("{ text: " + gql_string(part) + " }" for part in thread)
            metadata = ", metadata: { twitter: { thread: [ " + thread_entries + " ] } }"
        mutation = (
            "mutation { createPost(input: { text: " + gql_string(text) +
            ", channelId: " + gql_string(channel_id) +
            ", schedulingType: automatic, mode: addToQueue" + metadata + " }) { "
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
