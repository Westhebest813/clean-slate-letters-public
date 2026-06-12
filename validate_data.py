#!/usr/bin/env python3
"""Validate campaign data before generating or publishing letters."""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED_OFFICIAL_FIELDS = ("id", "salutation", "name", "title", "type", "notes")
OPTIONAL_TEXT_FIELDS = ("state", "email", "contact_url", "source_url")
PLACEHOLDER_RE = re.compile(r"\[[^\]]+\]")


def load_json(name):
    path = os.path.join(HERE, name)
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def add_error(errors, message):
    errors.append("ERROR: " + message)


def add_warning(warnings, message):
    warnings.append("WARN: " + message)


def validate_profile(profile, errors):
    for key in ("author", "cause", "story_facts", "key_arguments"):
        if key not in profile:
            add_error(errors, f"profile.json missing {key!r}")

    author = profile.get("author", {})
    for key in ("name", "city", "signoff_default"):
        if not author.get(key):
            add_error(errors, f"profile.json author missing {key!r}")

    cause = profile.get("cause", {})
    for key in ("short", "long"):
        if not cause.get(key):
            add_error(errors, f"profile.json cause missing {key!r}")

    for key in ("story_facts", "key_arguments"):
        values = profile.get(key, [])
        if not isinstance(values, list) or not values:
            add_error(errors, f"profile.json {key!r} must be a non-empty list")


def validate_angles(angles, errors):
    if "default" not in angles:
        add_error(errors, "angles.json must include a 'default' audience type")

    for audience_type, angle in angles.items():
        if audience_type.startswith("_"):
            continue
        for key in ("tone", "lead_with", "emphasize", "the_ask", "length"):
            if key not in angle:
                add_error(errors, f"angles.json {audience_type!r} missing {key!r}")
        if not isinstance(angle.get("emphasize"), list) or not angle.get("emphasize"):
            add_error(errors, f"angles.json {audience_type!r} emphasize must be a non-empty list")


def validate_officials(officials, angle_types, errors, warnings, allow_placeholders):
    if not isinstance(officials, list) or not officials:
        add_error(errors, "officials.json must be a non-empty list")
        return

    seen_ids = set()
    for index, official in enumerate(officials, start=1):
        label = official.get("id") or f"item #{index}"
        for field in REQUIRED_OFFICIAL_FIELDS:
            if field not in official:
                add_error(errors, f"{label}: missing {field!r}")

        official_id = official.get("id", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", official_id):
            add_error(errors, f"{label}: id must be lowercase slug text")
        if official_id in seen_ids:
            add_error(errors, f"{label}: duplicate id")
        seen_ids.add(official_id)

        audience_type = official.get("type")
        if audience_type not in angle_types:
            add_error(errors, f"{label}: type {audience_type!r} is not in angles.json")

        for field in ("salutation", "name", "title", "notes", *OPTIONAL_TEXT_FIELDS):
            value = official.get(field, "")
            if not isinstance(value, str):
                add_error(errors, f"{label}: {field!r} must be text")
                continue
            if PLACEHOLDER_RE.search(value):
                message = f"{label}: placeholder remains in {field!r}: {value}"
                if allow_placeholders:
                    add_warning(warnings, message)
                else:
                    add_error(errors, message)

        email = official.get("email", "")
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            add_warning(warnings, f"{label}: email does not look like a normal email address: {email}")


def main():
    allow_placeholders = "--allow-placeholders" in sys.argv
    errors = []
    warnings = []

    profile = load_json("profile.json")
    angles = load_json("angles.json")
    officials = load_json("officials.json")

    angle_types = {key for key in angles if not key.startswith("_")}
    validate_profile(profile, errors)
    validate_angles(angles, errors)
    validate_officials(officials, angle_types, errors, warnings, allow_placeholders)

    for warning in warnings:
        print(warning)
    for error in errors:
        print(error)

    if errors:
        print(f"\nValidation failed with {len(errors)} error(s).")
        return 1

    print(f"Validation passed: {len(officials)} recipients, {len(angle_types)} audience types.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
