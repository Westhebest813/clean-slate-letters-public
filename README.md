# Clean Slate Letters

Clean Slate Letters is a local-first civic letter generator for people who want
to ask lawmakers, journalists, faith leaders, businesses, and advocacy groups to
support record-sealing and second-chance policy.

It began as a Clean Slate campaign, but the public version is deliberately
state-neutral: import one state, add local officials by hand, or use the starter
national recipients and templates.

## Mission

Millions of people live with old records after serving their sentence, staying
out of trouble, rebuilding their lives, and trying to contribute. Clean Slate
policies give people who meet clear eligibility standards a path to ask for
record sealing, not erasure of accountability.

This project helps ordinary people participate:

- Generate respectful, personalized letters without paying for cloud AI.
- Keep the author's story and data on their own computer.
- Help volunteers reach many audiences without sounding copy-pasted.
- Make the campaign easy to adapt, improve, translate, and share.
- Push back against lifelong punishment after a sentence is complete, including
  barriers to housing, work, education, financial aid, and family stability.

## What It Does

- Runs with [Ollama](https://ollama.com) on your own machine.
- Uses only the Python standard library, no package install required.
- Includes a web UI and a command-line generator.
- Writes editable Markdown letters into `output/`.
- Uses audience-specific strategies so each letter has a different frame.
- Can optionally send reviewed letters by local SMTP when you configure `.env`.

## Quick Start

### Windows

Double-click `run.bat`, or run:

```powershell
.\run.bat
```

The local web app opens in your browser.

### Command Line

```powershell
# List recipients
python generate.py --list

# Generate every letter
python generate.py

# Generate one recipient by id substring
python generate.py --only desantis

# Options
python generate.py --model gpt-oss:20b
python generate.py --temperature 0.9
python generate.py --outdir output
```

Letters land in `output/` as Markdown, one file per recipient.

Always review and edit every letter before sending. Local models can make
mistakes, and advocacy works best when a real human gives the final yes.

## Requirements

- Python 3.9+
- Ollama running locally
- A local model pulled in Ollama, such as `gpt-oss:20b`

If Ollama is not running:

```powershell
ollama serve
```

## Check The Data

Before generating letters or publishing a fork, run:

```powershell
python validate_data.py
```

The validator checks JSON structure, duplicate IDs, missing fields, unknown
audience types, and `[bracketed]` placeholders. Placeholder recipients are useful
templates, but the app blocks them from generation until they are filled in.

For repository maintenance, where placeholder templates are expected, run:

```powershell
python validate_data.py --allow-placeholders
```

## Optional Email Sending

Recipient emails can be stored in `officials.json`. Sender credentials must not
be committed. To enable the per-letter `email` button:

```powershell
copy .env.example .env
```

Then fill in:

```text
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
MAIL_FROM=Your Name <your-email@gmail.com>
MAIL_REPLY_TO=your-email@gmail.com
```

Restart `server.py` after editing `.env`. The app sends one reviewed letter at a
time and asks for confirmation before sending.

## Repo Map

| Path | Purpose |
| --- | --- |
| `generate.py` | Command-line letter generator and prompt builder. |
| `server.py` | Local web server that connects the browser UI to Ollama. |
| `web/` | Frontend for selecting recipients and editing generated letters. |
| `profile.json` | Author story, cause, and core arguments. |
| `officials.json` | Recipient roster with names, titles, audience types, and notes. |
| `angles.json` | Audience strategies that drive tone and variation. |
| `build_officials.py` | Rebuilds the state-neutral starter recipient roster. |
| `import_state_officials.py` | Imports current state legislators from OpenStates CSV bulk data. |
| `validate_data.py` | Preflight checks for recipients, strategies, and profile data. |
| `run.bat` | Windows launcher for Ollama plus the local web app. |
| `output/` | Generated letters, ignored by git. |

## Customize It

Edit these files first:

| File | What To Change |
| --- | --- |
| `profile.json` | Replace the author, story facts, cause, and arguments. |
| `officials.json` | Add or remove recipients. |
| `angles.json` | Add audience types, tones, talking points, and asks. |

Recipient example:

```json
{
  "id": "rep-smith",
  "salutation": "Dear Representative Smith",
  "name": "Rep. Jane Smith",
  "title": "State House, District 38",
  "type": "state_legislator",
  "notes": "Sits on the criminal justice subcommittee.",
  "state": "Texas",
  "email": "rep.smith@example.gov",
  "contact_url": "https://example.gov/contact"
}
```

The `type` value should match a key in `angles.json`. If it does not, the
generator falls back to `default`.

## Help The Project

Good first contributions:

- Verify and update recipient rosters.
- Import a state roster with `python import_state_officials.py tx --mode append`.
- Add contact links, committee notes, and district metadata.
- Create versions for other states.
- Improve prompts for clearer, more human letters.
- Add accessibility and mobile UI improvements.
- Translate the app and campaign materials.
- Add tests for roster validation and prompt-building rules.

See `CONTRIBUTING.md` for the contribution flow.

## Safety And Responsibility

- Do not send unreviewed AI-generated letters.
- Do not add private contact lists, secrets, or personal records to git.
- Do not commit `.env`, SMTP passwords, app passwords, or private sender emails.
- Confirm officials, titles, and districts before sending.
- Keep letters truthful to the facts in `profile.json`.

## Import A State

OpenStates publishes current state legislator CSV files by state abbreviation.
To add a state roster:

```powershell
python import_state_officials.py tx --mode append
python validate_data.py --allow-placeholders
```

Use `--mode replace-state` to refresh only that state, or `--mode replace-all`
to build a file containing only that imported state.

## License

MIT. Use it, fork it, adapt it, and help people build a second-chance movement.
