#!/usr/bin/env python3
"""
Clean Slate letter generator.

Writes a unique, personalized letter to each government official / leader
in officials.json, using a local Ollama model. Each letter is tailored to
the recipient's "type" (see angles.json) and is explicitly varied so the
batch never reads like the same letter copy-pasted.

No third-party packages required -- standard library only.
Requires Ollama running locally (default http://localhost:11434).
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA_URL = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
if not OLLAMA_URL.startswith(("http://", "https://")):
    OLLAMA_URL = "http://" + OLLAMA_URL
if OLLAMA_URL.startswith("http://0.0.0.0"):
    OLLAMA_URL = OLLAMA_URL.replace("0.0.0.0", "localhost", 1)
DEFAULT_MODEL = "gpt-oss:20b"  # fast + good. gemma4:31b = best quality but slow to load
PLACEHOLDER_RE = re.compile(r"\[[^\]]+\]")
BANNED_STYLE_CHARS = ("—", "–", "*")
AI_TELLS = (
    "as an ai",
    "i hope this letter finds you well",
    "i am writing to express",
    "furthermore",
    "moreover",
    "in conclusion",
    "it is important to note",
    "i urge you to consider",
    "in today's society",
    "now more than ever",
    "at the end of the day",
)


def load(name):
    with open(os.path.join(HERE, name), "r", encoding="utf-8") as f:
        return json.load(f)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def ollama_chat(model, system, user, temperature):
    payload = {
        "model": model,
        "stream": False,
        "options": {"temperature": temperature},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    req = urllib.request.Request(
        OLLAMA_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        sys.exit(f"\nERROR talking to Ollama at {OLLAMA_URL}: {e}\n"
                 f"Is Ollama running? Try: ollama serve")
    return humanize(data["message"]["content"].strip())


def humanize(text):
    """Strip the tell-tale AI typography: em/en dashes, markdown, bullet markers.
    Guarantees no asterisks or long dashes regardless of what the model emits."""
    text = re.sub(r"(?is)^\s*(here is|here's|certainly|sure)[^\n]*\n+", "", text)
    text = re.sub(r"(?is)\b(as an ai|as a language model)[^.\n]*[.\n]", "", text)
    # long dashes -> comma+space (handle spaced and unspaced forms)
    text = re.sub(r"\s*[—–]\s*", ", ", text)
    # weird unicode hyphen/minus variants -> plain hyphen
    text = text.replace("‑", "-").replace("−", "-")
    # smart quotes -> straight
    text = (text.replace("“", '"').replace("”", '"')
                .replace("‘", "'").replace("’", "'"))
    # markdown bold/italic/headers
    text = text.replace("**", "").replace("__", "")
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
    # leading bullet markers (*, -, +) at start of a line -> remove
    text = re.sub(r"(?m)^\s*[\*\+•]\s+", "", text)
    text = re.sub(r"(?m)^\s*-\s+", "", text)
    # any stray remaining asterisks
    text = text.replace("*", "")
    # remove common letter-template filler that makes the result feel generated
    text = re.sub(r"(?i)\bi hope this letter finds you well[,.]?\s*", "", text)
    text = re.sub(r"(?i)\bi am writing to express my (strong )?(support|concern)[^.]*\.\s*", "", text)
    text = re.sub(r"(?i)\b(furthermore|moreover|in conclusion),?\s*", "", text)
    text = re.sub(r"(?i)\bit is important to note that\s*", "", text)
    # tidy artifacts
    text = re.sub(r" +,", ",", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"\s+([.;:!?])", r"\1", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def style_issues(text):
    issues = []
    found = [ch for ch in BANNED_STYLE_CHARS if ch in text]
    if found:
        issues.append("contains banned style characters: " + " ".join(found))
    lower = text.lower()
    stale = [phrase for phrase in AI_TELLS if phrase in lower]
    if stale:
        issues.append("contains AI/template-sounding phrase: " + ", ".join(stale[:4]))
    if re.search(r"(?m)^\s*(?:[-+*]|\d+[.)])\s+", text):
        issues.append("contains list formatting instead of plain paragraphs")
    return issues


def build_system(profile):
    a = profile["author"]
    facts = "\n".join(f"- {x}" for x in profile["story_facts"])
    args_ = "\n".join(f"- {x}" for x in profile["key_arguments"])
    return f"""You are a skilled letter writer helping {a['name']} of {a['city']} \
advocate for {profile['cause']['short']} ({profile['cause']['long']}).

You write sincere, dignified, persuasive letters in {a['name']}'s own first-person voice.
You are NOT a chatbot. Output ONLY the finished letter text -- no preamble, no notes,
no markdown headers, no "Here is your letter". Start with the salutation, end with the
sign-off and the author's name and city.

AUTHOR'S TRUE STORY (use selectively, never invent new facts):
{facts}

CORE ARGUMENTS (draw on these, do not dump them all):
{args_}

HARD RULES:
- Keep every factual claim true to the story above. Do not invent specifics.
- Use the author's city/state exactly as written in profile.json. Do not invent
  where the author has lived or claim lifelong residency anywhere.
- Do NOT claim to be the recipient's constituent or to live in their district UNLESS
  the recipient-specific notes explicitly say he is their constituent. Otherwise write
  as a concerned resident, citizen, or person affected by the issue, never "your
  constituent".
- Sound like a real human being writing by hand, not a form letter or AI.
- Write with a little natural unevenness: plain words, personal rhythm, and no
  polished template language. It should feel reviewed by a person before sending.
- Do NOT use em dashes or en dashes (the long dash). Use commas, periods, or
  parentheses instead. A normal hyphen is fine only inside a real compound word
  (for example "non-violent", "tough-on-crime").
- Do NOT use markdown, asterisks, bold, headings, numbered lists, or bullet-point
  lists. Write in plain paragraphs, the way a person types a real letter.
- Vary sentence length and rhythm. Contractions are good. Avoid robotic transitions
  like "Furthermore", "Moreover", "In conclusion", "I hope this letter finds you
  well", "I am writing to express", "It is important to note", and other stock AI
  phrases.
- Vary your wording, structure, and opening from any "AVOID" list you are given.
- Be concise and respectful. Make a clear, specific ASK.
"""


def build_user(official, angle, profile, avoid_openings):
    a = profile["author"]
    emphasize = "\n".join(f"- {x}" for x in angle["emphasize"])
    avoid = ""
    if avoid_openings:
        joined = "\n".join(f'- "{o}"' for o in avoid_openings)
        avoid = (f"\nAVOID reusing these opening lines / hooks already used in other "
                 f"letters this batch -- open differently:\n{joined}\n")
    notes = f"\nRecipient-specific notes: {official['notes']}" if official.get("notes") else ""
    contact = "\n".join(
        f"{label}: {official.get(field)}"
        for label, field in (("State/scope", "state"), ("Email", "email"), ("Contact page", "contact_url"))
        if official.get(field)
    )
    contact = f"\nRECIPIENT CONTACT INFO (for context, do not invent new details):\n{contact}" if contact else ""
    return f"""Write a complete letter to this recipient.

RECIPIENT: {official['name']} -- {official['title']}
SALUTATION TO USE: {official['salutation']},
AUDIENCE TYPE: {official['type']}
{contact}

STRATEGY FOR THIS AUDIENCE:
- Tone: {angle['tone']}
- Lead with the idea: {angle['lead_with']}
- Emphasize:
{emphasize}
- The specific ask: {angle['the_ask']}
- Target length: {angle['length']} (short = ~250-350 words, medium = ~400-550 words)
{notes}
{avoid}
Sign off as:
{a['signoff_default']}
{a['name']}
{a['city']}

Remember: output ONLY the letter, starting at the salutation."""


def first_line_hook(text):
    # grab the first non-salutation sentence as the "opening hook"
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for l in lines:
        if l.lower().startswith("dear") or l.endswith(","):
            continue
        return l[:160]
    return lines[1][:160] if len(lines) > 1 else ""


def main():
    ap = argparse.ArgumentParser(description="Generate personalized Clean Slate letters via local Ollama.")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Ollama model (default {DEFAULT_MODEL})")
    ap.add_argument("--temperature", type=float, default=0.8, help="Higher = more varied wording (default 0.8)")
    ap.add_argument("--only", help="Only generate for this official id (substring match)")
    ap.add_argument("--list", action="store_true", help="List officials and exit")
    ap.add_argument("--outdir", default=os.path.join(HERE, "output"), help="Output folder")
    ap.add_argument("--allow-placeholders", action="store_true", help="Allow recipients with [bracketed] placeholders")
    args = ap.parse_args()

    profile = load("profile.json")
    angles = load("angles.json")
    officials = load("officials.json")

    if args.list:
        for o in officials:
            print(f"  {o['id']:<24} {o['type']:<18} {o['name']}")
        return

    if args.only:
        officials = [o for o in officials if args.only.lower() in o["id"].lower()]
        if not officials:
            sys.exit(f"No official id matching '{args.only}'.")

    if not args.allow_placeholders:
        blocked = []
        for official in officials:
            text = " ".join(str(official.get(field, "")) for field in ("salutation", "name", "title", "notes"))
            if PLACEHOLDER_RE.search(text):
                blocked.append(official["id"])
        if blocked:
            joined = ", ".join(blocked[:12])
            more = "" if len(blocked) <= 12 else f", and {len(blocked) - 12} more"
            sys.exit(
                "Refusing to generate for recipients with [bracketed] placeholders: "
                f"{joined}{more}.\n"
                "Replace placeholders in officials.json or rerun with --allow-placeholders."
            )

    os.makedirs(args.outdir, exist_ok=True)
    system = build_system(profile)
    avoid_openings = []

    print(f"Model: {args.model}  |  temp: {args.temperature}  |  {len(officials)} letter(s)\n")
    for o in officials:
        angle = angles.get(o["type"], angles["default"])
        user = build_user(o, angle, profile, avoid_openings)
        print(f"-> Writing to {o['name']} ({o['type']}) ...", flush=True)
        letter = ollama_chat(args.model, system, user, args.temperature)
        avoid_openings.append(first_line_hook(letter))

        path = os.path.join(args.outdir, f"{slug(o['id'])}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(letter + "\n")
        print(f"   saved {path}\n")

    print("Done. Review every letter before sending. Fill in any [bracketed] names/districts.")


if __name__ == "__main__":
    main()
