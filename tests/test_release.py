import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
NO_RELEASE_TYPES = (
    'build',
    'chore',
    'ci',
    'docs',
    'refactor',
    'style',
    'test',
)


@pytest.fixture
def next_version(tmp_path):
    """Version git-cliff gives for commits made after release v0.1.0."""
    env = os.environ | {
        'GIT_CONFIG_GLOBAL': os.devnull,
        'GIT_CONFIG_SYSTEM': os.devnull,
        'GIT_AUTHOR_NAME': 'test',
        'GIT_AUTHOR_EMAIL': 'test@example.invalid',
        'GIT_COMMITTER_NAME': 'test',
        'GIT_COMMITTER_EMAIL': 'test@example.invalid',
        # No network and no cached responses: a release must not need them.
        'HTTPS_PROXY': 'http://127.0.0.1:9',
        'https_proxy': 'http://127.0.0.1:9',
        'XDG_CACHE_HOME': str(tmp_path / 'cache'),
    }

    def run(*command):
        result = subprocess.run(
            command,
            cwd=tmp_path,
            env=env,
            check=True,
            capture_output=True,
            encoding='utf-8',
            timeout=30,
        )
        return result.stdout.strip()

    def commit(message):
        run('git', 'commit', '--quiet', '--allow-empty', '-m', message)

    def version(*messages):
        run('git', 'init', '--quiet')
        commit('feat: start')
        run('git', 'tag', 'v0.1.0')
        for message in messages:
            commit(message)
        # From mise, because an editor runs the tests without it on PATH.
        git_cliff = run('mise', '-C', str(ROOT), 'which', 'git-cliff')
        return run(
            git_cliff, '--config', str(ROOT / 'cliff.toml'), '--bumped-version'
        )

    return version


@pytest.mark.parametrize('commit_type', NO_RELEASE_TYPES)
def test_type_without_release_keeps_version(next_version, commit_type):
    messages = (f'{commit_type}: a', f'{commit_type}(core): b')
    assert next_version(*messages) == 'v0.1.0'


# A type without a release of its own: cliff.toml must not ignore it here.
@pytest.mark.parametrize(
    'message',
    [
        'refactor!: a',
        'refactor(core)!: a',
        'refactor: a\n\nBody.\n\nBREAKING CHANGE: b',
    ],
)
def test_breaking_change_gives_major_release(next_version, message):
    assert next_version(message) == 'v1.0.0'


@pytest.mark.parametrize('commit_type', ['fix', 'perf', 'revert'])
def test_fix_gives_patch_release(next_version, commit_type):
    assert next_version(f'{commit_type}: a', 'docs: b') == 'v0.1.1'


def test_largest_change_decides(next_version):
    assert next_version('fix: a', 'feat: b', 'ci: c') == 'v0.2.0'


def test_merge_commit_gives_no_release(next_version):
    assert next_version('docs: a', 'Merge pull request #1') == 'v0.1.0'
