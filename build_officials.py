#!/usr/bin/env python3
"""Build the public starter officials.json roster.

This starter file is intentionally state-neutral. To add a state legislature,
run import_state_officials.py, for example:

    python import_state_officials.py fl --mode append

The importer uses OpenStates current legislator CSV files and preserves email,
official links, source URLs, addresses, and phone numbers when available.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def recipient(
    id,
    salutation,
    name,
    title,
    type,
    notes="",
    state="NATIONAL",
    email="",
    contact_url="",
    source_url="",
):
    return {
        "id": id,
        "salutation": salutation,
        "name": name,
        "title": title,
        "type": type,
        "notes": notes,
        "state": state,
        "email": email,
        "contact_url": contact_url,
        "source_url": source_url,
    }


officials = [
    recipient(
        "president-donald-j-trump",
        "Dear President Trump",
        "President Donald J. Trump",
        "President of the United States",
        "president",
        "Official White House contact form accepts messages to the President at https://www.whitehouse.gov/contact/. Ask for national leadership on responsible Clean Slate, reentry, employment, and family stability policy.",
        contact_url="https://www.whitehouse.gov/contact/",
        source_url="https://www.whitehouse.gov/contact/",
    ),
    recipient(
        "vice-president-jd-vance",
        "Dear Vice President Vance",
        "Vice President JD Vance",
        "Vice President of the United States",
        "vice_president",
        "Official White House contact form accepts messages to the Vice President at https://www.whitehouse.gov/contact/. Ask him to elevate second-chance policy with senators and national audiences.",
        contact_url="https://www.whitehouse.gov/contact/",
        source_url="https://www.whitehouse.gov/contact/",
    ),
    recipient(
        "us-doj-reentry-policy",
        "Dear Attorney General and Department of Justice Leadership",
        "U.S. Department of Justice",
        "Federal justice and reentry policy leadership",
        "federal_agency",
        "Ask DOJ to support responsible Clean Slate, reentry, employment, and recidivism-reduction policy through guidance, research, and testimony when appropriate.",
    ),
    recipient(
        "us-office-pardon-attorney",
        "Dear Office of the Pardon Attorney",
        "Office of the Pardon Attorney",
        "U.S. Department of Justice",
        "federal_agency",
        "Ask the office to recognize rehabilitation and second chances in federal clemency and record-relief conversations. This is not a substitute for legal advice or a formal petition.",
    ),
    recipient(
        "us-bop-reentry-services",
        "Dear Reentry Services Leadership",
        "Federal Bureau of Prisons Reentry Services",
        "Federal Bureau of Prisons",
        "federal_agency",
        "Ask BOP reentry leadership to support policies that remove unnecessary employment and housing barriers after people complete their sentences and prove rehabilitation.",
    ),
    recipient(
        "us-senate-judiciary-committee",
        "Dear Chair, Ranking Member, and Members of the Senate Judiciary Committee",
        "U.S. Senate Judiciary Committee",
        "United States Senate",
        "judiciary_committee",
        "Ask the committee to consider federal Clean Slate, expungement, record-sealing, and reentry legislation with clear eligibility standards and public-safety protections.",
    ),
    recipient(
        "us-house-judiciary-committee",
        "Dear Chair, Ranking Member, and Members of the House Judiciary Committee",
        "U.S. House Judiciary Committee",
        "United States House of Representatives",
        "judiciary_committee",
        "Ask the committee to hold hearings and consider responsible federal Clean Slate, record-sealing, and reentry legislation.",
    ),
    recipient(
        "ap-newsroom",
        "Dear Editor",
        "Associated Press",
        "National Newsroom",
        "news_outlet",
        "Pitch Clean Slate as a national second-chance, workforce, public-safety, and family-stability story with a human example.",
    ),
    recipient(
        "npr-newsroom",
        "Dear Editor",
        "NPR",
        "National Newsroom",
        "news_outlet",
        "Pitch a human-interest and policy story about Clean Slate, reentry, work, and families.",
    ),
    recipient(
        "usa-today-opinion",
        "Dear Opinion Editor",
        "USA TODAY Opinion",
        "National Opinion Desk",
        "news_outlet",
        "Pitch an op-ed or personal essay about why responsible Clean Slate policy matters for work, family, accountability, and public safety.",
    ),
    recipient(
        "state-governor",
        "Dear Governor [Last Name]",
        "[State Governor]",
        "Governor",
        "state_legislator",
        "Template recipient. Replace with the governor for the user's state.",
        state="[STATE]",
    ),
    recipient(
        "state-attorney-general",
        "Dear Attorney General [Last Name]",
        "[State Attorney General]",
        "Attorney General",
        "attorney_general",
        "Template recipient. Replace with the attorney general for the user's state.",
        state="[STATE]",
    ),
    recipient(
        "state-corrections-agency",
        "Dear Secretary or Director",
        "[State Corrections Agency]",
        "State Department of Corrections",
        "corrections_agency",
        "Template recipient. Replace with the state corrections agency, secretary, director, or reentry office.",
        state="[STATE]",
    ),
    recipient(
        "state-judiciary-committee",
        "Dear Chair and Members of the Judiciary Committee",
        "[State Judiciary Committee]",
        "State legislative judiciary committee",
        "judiciary_committee",
        "Template recipient. Replace with the relevant House, Assembly, or Senate judiciary committee.",
        state="[STATE]",
    ),
    recipient(
        "local-news-outlet",
        "Dear Editor",
        "[Local News Outlet]",
        "Newsroom / Opinion Desk",
        "news_outlet",
        "Template recipient. Replace with the local newspaper, TV station, public radio station, or opinion desk.",
        state="[STATE]",
    ),
    recipient(
        "reform-org",
        "Dear [Organization] Team",
        "[Reform Organization]",
        "Criminal justice reform organization",
        "reform_org",
        "Template recipient. Ask them to amplify and connect you to lawmakers.",
        state="[STATE]",
    ),
]


with open(os.path.join(HERE, "officials.json"), "w", encoding="utf-8") as f:
    json.dump(officials, f, indent=2, ensure_ascii=False)

print(f"Wrote {len(officials)} starter officials to officials.json")
