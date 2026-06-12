# Recipient Strategy

Clean Slate advocacy should reach the people who can directly change law and the
people who can help create public pressure for change.

## Priority Audiences

- State House or Assembly representatives, because state record-sealing policy usually needs state legislation.
- State senators, because Senate sponsorship and committee movement are essential.
- The Governor, because public support or opposition can shape whether a bill survives.
- The Attorney General, because public-safety framing matters to lawmakers and voters.
- U.S. senators and representatives, because federal Clean Slate and reentry policy matter too.
- Advocacy groups, journalists, faith leaders, employers, and law enforcement voices, because coalitions move bills.

## Source Of Truth

Official rosters change. Before a major campaign wave, verify recipients against:

- OpenStates current legislator CSV files: https://data.openstates.org/people/current/[state].csv
- The state House, Assembly, and Senate official pages for the target state.
- The governor, attorney general, corrections agency, and judiciary committee official pages for the target state.
- U.S. House Clerk member directory and vacancy notices: https://clerk.house.gov/Members
- U.S. Senate official senators page: https://www.senate.gov/senators/

## Importing State Legislators

Use the importer:

```powershell
python import_state_officials.py tx --mode append
```

The importer preserves email, official links, source URLs, addresses, and phone
numbers when OpenStates provides them. Always verify before sending, because
official rosters and contact details change.

## Quality Bar

- Do not claim the author is a constituent unless `notes` explicitly says so.
- Do not send letters to placeholder recipients like `[Faith Leader]`.
- Do not send letters with unverified titles, districts, or offices.
- Do not mass-send without reading each letter.
- Keep the ask specific, respectful, and lawful.
