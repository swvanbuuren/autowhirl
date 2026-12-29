import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]
TASKS = tomllib.loads((ROOT / 'mise.toml').read_text('utf-8'))['tasks']
HEAVY = re.compile(
    r'cmake --build|uv sync|ctest|pytest|autowhirl|studies/|zensical'
)


def test_tasks_cannot_exhaust_the_memory():
    # Without the limit, a compiler has frozen a computer.
    assert [
        name
        for name, task in TASKS.items()
        if HEAVY.search(str(task.get('run')))
        and not task.get('shell', '').startswith('tools/limited.sh ')
    ] == []


def test_documentation_lists_every_task():
    page = (ROOT / 'docs' / 'tasks.md').read_text('utf-8')
    assert [
        task for task in TASKS if f'| `mise run {task}` |' not in page
    ] == []
