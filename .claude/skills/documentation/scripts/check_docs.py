"""Build the documentation, check the rendered pages and take screenshots.

Run from anywhere in the repository::

    uv run --no-sync python .claude/skills/documentation/scripts/check_docs.py \
        [--out DIR] [docs/page.md ...]

All pages are checked; only the named pages are photographed. The exit code
is 1 if anything was found.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DOCS = ROOT / 'docs'
SITE = ROOT / 'site'

ANSI = re.compile(r'\x1b\[[0-9;]*m')
BUILD_PROBLEM = re.compile(
    r'warning|error|could not|[1-9]\d* issues? found', re.IGNORECASE
)
LABEL = re.compile(r'\\label\{([^}]*)\}')
REFERENCE = re.compile(r'\\(?:eq)?ref\{([^}]*)\}')
NUMBERED = re.compile(r'\\begin\{(?:equation|align|gather|multline)\}|\\tag\b')
# Source syntax that should not survive in the text of a rendered page.
LEFTOVERS = {
    'LaTeX outside math': re.compile(r'\\(?:eq)?ref\{|\\[()\[\]]|\\begin\{'),
    'list without a blank line before it': re.compile(r'\n(?:[-*]|1\.) '),
    'footnote (not enabled)': re.compile(r'\[\^[^\]]+\]'),
    'attribute list (not enabled)': re.compile(r'\{:? ?[#.][\w-]+ ?\}'),
}

WIDTH = 1400
SLICE_HEIGHT = 1500
LATE_IMAGE = '/late-image.png'
RENDER_SECONDS = 5
VOID_TAGS = frozenset({'br', 'hr', 'img', 'input', 'link', 'meta', 'wbr'})


class PageText(HTMLParser):
    """Collect the text and the math of a page's article, without code."""

    def __init__(self) -> None:
        """Start outside the article."""
        super().__init__()
        self.text = ''
        self.math: list[str] = []
        self._stack: list[str] = []

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        """Track where the parser is: article, math, code or elsewhere."""
        if tag in VOID_TAGS:
            return
        classes = (dict(attrs).get('class') or '').split()
        if 'arithmatex' in classes:
            self._stack.append('math')
            self.math.append('')
        elif tag in {'code', 'pre', 'script', 'style'}:
            self._stack.append('code')
        else:
            self._stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        """Leave the innermost element."""
        if tag not in VOID_TAGS and self._stack:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        """Add the data to the text or to the current equation."""
        if 'article' not in self._stack or 'code' in self._stack:
            return
        if 'math' in self._stack:
            self.math[-1] += data
        else:
            self.text += data


def build() -> list[str]:
    """Run `mise run docs` and return its problems."""
    result = subprocess.run(
        ['mise', 'run', 'docs'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=300,
    )
    output = ANSI.sub('', result.stdout + result.stderr)
    sys.stdout.write(output)
    if result.returncode != 0:
        return [f'build: failed with exit code {result.returncode}']
    return [
        f'build: {line.strip()}'
        for line in output.splitlines()
        if BUILD_PROBLEM.search(line)
    ]


def rendered(page: Path) -> Path:
    """Return the HTML file of a Markdown page."""
    relative = page.relative_to(DOCS)
    if page.stem == 'index':
        return SITE / relative.with_suffix('.html')
    return SITE / relative.with_suffix('') / 'index.html'


def nav_pages(entry: object) -> Iterator[str]:
    """Yield the page paths in a navigation entry."""
    match entry:
        case str():
            yield entry
        case list():
            for item in entry:
                yield from nav_pages(item)
        case dict():
            for item in entry.values():
                yield from nav_pages(item)


def check_navigation(pages: Sequence[Path]) -> list[str]:
    """Compare the pages in docs/ with the navigation."""
    config = tomllib.loads((ROOT / 'zensical.toml').read_text(encoding='utf-8'))
    listed = set(nav_pages(config['project']['nav']))
    present = {page.relative_to(DOCS).as_posix() for page in pages}
    return [
        *(f'{name}: not in nav' for name in sorted(present - listed)),
        *(
            f'zensical.toml: nav lists missing page {name}'
            for name in sorted(listed - present)
            if '://' not in name
        ),
    ]


def check_page(page: Path, owners: dict[str, str]) -> list[str]:
    """Check one rendered page; `owners` maps known labels to their page."""
    name = page.relative_to(DOCS).as_posix()
    html = rendered(page)
    if not html.is_file():
        return [f'{name}: was not rendered']
    parser = PageText()
    parser.feed(html.read_text(encoding='utf-8'))

    problems = []
    for problem, pattern in LEFTOVERS.items():
        problems += [
            f'{name}: {problem}: {snippet(parser.text, found.start())!r}'
            for found in pattern.finditer(parser.text)
        ]
    labels = set()
    for equation in parser.math:
        for label in LABEL.findall(equation):
            labels.add(label)
            if label in owners:
                problems.append(
                    f'{name}: label {label} also defined in {owners[label]}'
                )
            owners[label] = name
            if not NUMBERED.search(equation):
                problems.append(
                    f'{name}: {label} has no number (no equation environment)'
                )
    problems += [
        f'{name}: reference to {label}, which is not on this page'
        for equation in parser.math
        for label in REFERENCE.findall(equation)
        if label not in labels
    ]
    return problems


def snippet(text: str, start: int) -> str:
    """Return a short piece of text around a position."""
    return ' '.join(text[max(0, start - 20) : start + 40].split())


def screenshot(page: Path, base_url: str, out: Path) -> list[Path]:
    """Photograph a page, cut into slices that stay readable."""
    path = rendered(page).relative_to(SITE).as_posix()
    name = page.relative_to(DOCS).with_suffix('').as_posix().replace('/', '-')
    for old in out.glob(f'{name}-[0-9][0-9].png'):
        old.unlink()
    with tempfile.TemporaryDirectory() as profile:
        image = Path(profile) / 'page.png'
        subprocess.run(
            [
                'firefox',
                '--headless',
                '--no-remote',
                '--profile',
                profile,
                f'--window-size={WIDTH}',
                '--screenshot',
                str(image),
                f'{base_url}/{path}',
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
        if shutil.which('magick') is None:
            return [Path(shutil.copy(image, out / f'{name}-00.png'))]
        subprocess.run(
            [
                'magick',
                str(image),
                '-crop',
                f'{WIDTH}x{SLICE_HEIGHT}',
                '+repage',
                str(out / f'{name}-%02d.png'),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
    return sorted(out.glob(f'{name}-[0-9][0-9].png'))


class SiteHandler(SimpleHTTPRequestHandler):
    """Serve the site, and hold back the load event of its pages.

    Firefox takes the screenshot on that event, but MathJax and Mermaid draw
    after it. An image that arrives late gives them time to finish.
    """

    def do_GET(self) -> None:
        """Serve pages with the late image added, other files unchanged."""
        if self.path == LATE_IMAGE:
            time.sleep(RENDER_SECONDS)
            self.send_error(404)
        elif self.path.endswith('.html'):
            html = Path(self.translate_path(self.path)).read_bytes()
            image = f'<img src="{LATE_IMAGE}" style="display:none"></body>'
            html = html.replace(b'</body>', image.encode())
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        else:
            super().do_GET()

    def log_message(self, *_args: object) -> None:
        """Discard the message."""


def screenshots(pages: Sequence[Path], out: Path) -> list[Path]:
    """Serve the site locally and photograph the pages, two at a time."""
    out.mkdir(parents=True, exist_ok=True)
    handler = partial(SiteHandler, directory=str(SITE))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        shoot = partial(
            screenshot,
            base_url=f'http://127.0.0.1:{server.server_port}',
            out=out,
        )
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                return [
                    image
                    for images in pool.map(shoot, pages)
                    for image in images
                ]
        finally:
            server.shutdown()


def main() -> int:
    """Build, check and photograph; return the exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', nargs='*', type=Path)
    parser.add_argument('--out', type=Path, help='screenshot directory')
    options = parser.parse_args()
    chosen = [page.resolve() for page in options.pages]
    pages = sorted(DOCS.rglob('*.md'))
    for page in chosen:
        if page not in pages:
            parser.error(f'not a page in {DOCS}: {page}')

    problems = build()
    if not any('failed' in problem for problem in problems):
        problems += check_navigation(pages)
        owners: dict[str, str] = {}
        for page in pages:
            problems += check_page(page, owners)
        if chosen:
            out = options.out or Path(tempfile.mkdtemp(prefix='docs-shots-'))
            for image in screenshots(chosen, out):
                sys.stdout.write(f'screenshot: {image}\n')

    for problem in problems:
        sys.stdout.write(f'PROBLEM {problem}\n')
    sys.stdout.write(f'{len(pages)} pages, {len(problems)} problems\n')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
