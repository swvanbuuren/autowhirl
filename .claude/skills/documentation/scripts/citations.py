"""List publications that cite the sources of the theory pages.

Run from anywhere in the repository::

    uv run --no-sync python .claude/skills/documentation/scripts/citations.py

Follows the sources marked "yes" in `theory-sources.md` with OpenAlex, which
needs network access, and leaves out every DOI that the file already contains.
Only the DOIs of the sources are sent.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1] / 'theory-sources.md'
API = 'https://api.openalex.org/works'
DOI = re.compile(r'\b10\.\d{4,9}/[^\s|)]+')


def fetch(path: str) -> dict:
    """Return the answer of OpenAlex to a query."""
    with urllib.request.urlopen(f'{API}{path}', timeout=30) as response:
        return json.load(response)


def citing(doi: str) -> list[dict]:
    """Return all works that cite the work with this DOI, newest first."""
    identifier = fetch(f'/doi:{doi}')['id'].rsplit('/', 1)[-1]
    works = []
    cursor = '*'
    while cursor:
        query = urllib.parse.urlencode(
            {
                'filter': f'cites:{identifier}',
                'sort': 'publication_year:desc',
                'per-page': 100,
                'cursor': cursor,
            }
        )
        page = fetch(f'?{query}')
        works += page['results']
        cursor = page['meta']['next_cursor']
    return works


def main() -> None:
    """Print the publications that are not screened yet, for each source."""
    text = SOURCES.read_text(encoding='utf-8')
    known = {doi.lower() for doi in DOI.findall(text)}
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.split('|')]
        if len(cells) < 5 or cells[3] != 'yes':
            continue
        works = citing(cells[2])
        new = [
            work
            for work in works
            if (work['doi'] or '').removeprefix('https://doi.org/').lower()
            not in known
        ]
        sys.stdout.write(f'\n{cells[1]}: {len(new)} of {len(works)} new\n')
        for work in new:
            location = work['doi'] or work['id']
            access = work['open_access']['oa_url'] or 'no open copy known'
            sys.stdout.write(
                f'- {work["publication_year"]} {work["title"]}\n'
                f'  {location} ({access})\n'
            )


if __name__ == '__main__':
    main()
