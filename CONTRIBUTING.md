# Contributing

Thank you for helping make Clean Slate Letters easier for everyone to use.

## Project Values

- Local-first: people should be able to run this without cloud accounts or API keys.
- Human-led: generated letters should always be reviewed and edited by a person.
- Truthful: prompts and examples should not encourage invented facts.
- Reusable: improvements should help other states, causes, and communities adapt it.
- Welcoming: assume contributors are learning, volunteering, and showing up in good faith.

## Ways To Help

- Update recipient rosters and verify names, titles, districts, and salutations.
- Add new audience strategies in `angles.json`.
- Improve setup instructions for Windows, macOS, and Linux.
- Improve accessibility, keyboard navigation, and mobile layout in `web/`.
- Add validation for JSON files and generated roster data.
- Create state-specific roster builders.
- Translate documentation and UI copy.

## Development Setup

This project intentionally uses the Python standard library only.

```powershell
python --version
python generate.py --list
python validate_data.py --allow-placeholders
python -m py_compile generate.py server.py build_officials.py validate_data.py
```

To run the local UI:

```powershell
python server.py
```

You also need Ollama running locally if you want to generate letters.

## Before Opening A Pull Request

- Run `python generate.py --list`.
- Run `python validate_data.py --allow-placeholders`.
- Run `python -m py_compile generate.py server.py build_officials.py validate_data.py`.
- Validate edited JSON files.
- Do not commit `output/`, `__pycache__/`, `.pyc` files, local model files, or private notes.
- If you change prompts, generate at least one sample locally and read it for truthfulness.

## Data Guidelines

Public official names and titles are useful. Private personal data is not.

Do not contribute:

- Private email lists or phone numbers.
- Personal criminal records or legal documents.
- Secrets, API keys, access tokens, or local machine paths.
- Claims about a person or official that you cannot verify.

## Style

- Keep code small, readable, and dependency-free unless there is a strong reason.
- Prefer clear JSON fields over clever parsing.
- Use plain language in user-facing text.
- Avoid prompt changes that make letters more aggressive, deceptive, or spammy.
