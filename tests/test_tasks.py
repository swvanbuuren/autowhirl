import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_documentation_lists_every_task():
    tasks = tomllib.loads((ROOT / 'mise.toml').read_text('utf-8'))['tasks']
    page = (ROOT / 'docs' / 'tasks.md').read_text('utf-8')
    assert [
        task for task in tasks if f'| `mise run {task}` |' not in page
    ] == []
