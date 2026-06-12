#!/usr/bin/env python3
"""Import current state legislators from OpenStates CSV bulk data.

Examples:
    python import_state_officials.py fl --mode append
    python import_state_officials.py tx --mode replace-state
    python import_state_officials.py ca --out california-officials.json

OpenStates publishes current legislator CSV files at:
https://data.openstates.org/people/current/[abbr].csv
"""

import argparse
import csv
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_NAMES = {
    "al": "Alabama", "ak": "Alaska", "az": "Arizona", "ar": "Arkansas", "ca": "California",
    "co": "Colorado", "ct": "Connecticut", "de": "Delaware", "fl": "Florida", "ga": "Georgia",
    "hi": "Hawaii", "id": "Idaho", "il": "Illinois", "in": "Indiana", "ia": "Iowa",
    "ks": "Kansas", "ky": "Kentucky", "la": "Louisiana", "me": "Maine", "md": "Maryland",
    "ma": "Massachusetts", "mi": "Michigan", "mn": "Minnesota", "ms": "Mississippi",
    "mo": "Missouri", "mt": "Montana", "ne": "Nebraska", "nv": "Nevada", "nh": "New Hampshire",
    "nj": "New Jersey", "nm": "New Mexico", "ny": "New York", "nc": "North Carolina",
    "nd": "North Dakota", "oh": "Ohio", "ok": "Oklahoma", "or": "Oregon",
    "pa": "Pennsylvania", "ri": "Rhode Island", "sc": "South Carolina", "sd": "South Dakota",
    "tn": "Tennessee", "tx": "Texas", "ut": "Utah", "vt": "Vermont", "va": "Virginia",
    "wa": "Washington", "wv": "West Virginia", "wi": "Wisconsin", "wy": "Wyoming",
    "dc": "District of Columbia",
}
GOVERNORS = {
    "al": "Kay Ivey", "ak": "Mike Dunleavy", "az": "Katie Hobbs", "ar": "Sarah Huckabee Sanders",
    "ca": "Gavin Newsom", "co": "Jared Polis", "ct": "Ned Lamont", "de": "Matt Meyer",
    "fl": "Ron DeSantis", "ga": "Brian Kemp", "hi": "Josh Green", "id": "Brad Little",
    "il": "JB Pritzker", "in": "Mike Braun", "ia": "Kim Reynolds", "ks": "Laura Kelly",
    "ky": "Andy Beshear", "la": "Jeff Landry", "me": "Janet Mills", "md": "Wes Moore",
    "ma": "Maura Healey", "mi": "Gretchen Whitmer", "mn": "Tim Walz", "ms": "Tate Reeves",
    "mo": "Mike Kehoe", "mt": "Greg Gianforte", "ne": "Jim Pillen", "nv": "Joe Lombardo",
    "nh": "Kelly Ayotte", "nj": "Mikie Sherrill", "nm": "Michelle Lujan Grisham",
    "ny": "Kathy Hochul", "nc": "Josh Stein", "nd": "Kelly Armstrong", "oh": "Mike DeWine",
    "ok": "Kevin Stitt", "or": "Tina Kotek", "pa": "Josh Shapiro", "ri": "Dan McKee",
    "sc": "Henry McMaster", "sd": "Larry Rhoden", "tn": "Bill Lee", "tx": "Greg Abbott",
    "ut": "Spencer Cox", "vt": "Phil Scott", "va": "Abigail Spanberger", "wa": "Bob Ferguson",
    "wv": "Patrick Morrisey", "wi": "Tony Evers", "wy": "Mark Gordon",
}


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def slug(text):
    text = text.lower()
    text = text.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def last_name(row):
    family = (row.get("family_name") or "").strip()
    if family:
        return family
    return (row.get("name") or "Official").split()[-1]


def title_for(row, state_name):
    chamber = row.get("current_chamber")
    district = row.get("current_district") or ""
    if chamber == "upper":
        return f"{state_name} Senate, District {district}"
    if chamber == "lower":
        return f"{state_name} House of Representatives, District {district}"
    return f"{state_name} Legislature, District {district}".strip()


def type_for(row):
    return "state_legislator"


def prefix_for(row):
    return "Senator" if row.get("current_chamber") == "upper" else "Representative"


def clean_join(parts):
    return "; ".join(p.strip() for p in parts if p and p.strip())


def row_to_official(row, abbr, state_name):
    prefix = prefix_for(row)
    name = (row.get("name") or "").strip()
    district = slug(row.get("current_district") or "district")
    chamber = "sen" if row.get("current_chamber") == "upper" else "house"
    links = clean_join((row.get("links", ""), row.get("sources", "")))
    phone = clean_join((row.get("capitol_voice", ""), row.get("district_voice", "")))
    address = clean_join((row.get("capitol_address", ""), row.get("district_address", "")))
    notes = clean_join((
        f"Imported from OpenStates current legislator CSV for {state_name}.",
        f"Party: {row.get('current_party', '')}." if row.get("current_party") else "",
        f"Phone: {phone}." if phone else "",
        f"Address: {address}." if address else "",
    ))
    return {
        "id": f"{abbr}-{chamber}-{district}-{slug(name)}",
        "salutation": f"Dear {prefix} {last_name(row)}",
        "name": f"{prefix[:3]}. {name}" if prefix == "Representative" else f"Sen. {name}",
        "title": title_for(row, state_name),
        "type": type_for(row),
        "notes": notes,
        "state": state_name,
        "email": (row.get("email") or "").strip(),
        "contact_url": (row.get("links") or "").split(";")[0].strip(),
        "source_url": (row.get("sources") or "").split(";")[0].strip() or links.split(";")[0].strip(),
    }


def governor_official(abbr, state_name):
    name = GOVERNORS.get(abbr)
    if not name:
        return None
    family = name.split()[-1]
    return {
        "id": f"{abbr}-governor-{slug(name)}",
        "salutation": f"Dear Governor {family}",
        "name": f"Gov. {name}",
        "title": f"Governor of {state_name}",
        "type": "state_legislator",
        "notes": "Governor imported from current governor roster references. Verify the official contact page before sending.",
        "state": state_name,
        "email": "",
        "contact_url": "https://www.usa.gov/state-governor",
        "source_url": "https://www.nga.org/governors/",
    }


def fetch_csv(abbr):
    url = f"https://data.openstates.org/people/current/{abbr}.csv"
    with urllib.request.urlopen(url, timeout=60) as resp:
        return resp.read().decode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description="Import current state legislators from OpenStates CSV.")
    parser.add_argument("state", help="Two-letter state abbreviation, such as fl, tx, ca")
    parser.add_argument("--mode", choices=("append", "replace-state", "replace-all"), default="append")
    parser.add_argument("--out", default=os.path.join(HERE, "officials.json"))
    parser.add_argument("--no-governor", action="store_true", help="Do not add the state governor recipient")
    args = parser.parse_args()

    abbr = args.state.lower()
    if abbr not in STATE_NAMES:
        raise SystemExit(f"Unknown or unsupported state abbreviation: {args.state}")
    state_name = STATE_NAMES[abbr]

    text = fetch_csv(abbr)
    rows = list(csv.DictReader(text.splitlines()))
    imported = [row_to_official(row, abbr, state_name) for row in rows if row.get("name")]
    gov = None if args.no_governor else governor_official(abbr, state_name)
    if gov:
        imported.insert(0, gov)

    existing = [] if args.mode == "replace-all" else load_json(args.out, [])
    if args.mode == "replace-state":
        existing = [o for o in existing if (o.get("state") or "").lower() != state_name.lower()]

    by_id = {o["id"]: o for o in existing if o.get("id")}
    for official in imported:
        by_id[official["id"]] = official

    out = list(by_id.values())
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)

    print(f"Imported {len(imported)} {state_name} legislators. Wrote {len(out)} recipients to {args.out}.")


if __name__ == "__main__":
    main()
