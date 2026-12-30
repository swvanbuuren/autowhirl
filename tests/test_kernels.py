"""The compiled C++ kernels are straight-line code (dev/PLAN.md section 5)."""

import itertools
import re
import shutil
import subprocess
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

import pytest

OBJECTS = (
    Path(__file__).parents[1] / 'build/release/cpp/tests/CMakeFiles/kernels.dir'
)
FUNCTION = re.compile(r'^[0-9a-f]+ <(.+)>:$')
INSTRUCTION = re.compile(r'^ *([0-9a-f]+):\t(\S+) *(.*)$')
RELOCATION = re.compile(r'R_X86_64_PLT32\t(.+)-0x4$')


@pytest.fixture(scope='module')
def functions() -> dict[str, list[str]]:
    """Disassembled lines per function."""
    compiler = shutil.which('g++')
    assert compiler is not None
    objdump = subprocess.run(
        [compiler, '-print-prog-name=objdump'],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    (path,) = OBJECTS.glob('*.o')
    text = subprocess.run(
        [objdump, '-dr', '--no-show-raw-insn', path],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    result = {}
    lines = []
    for line in text.splitlines():
        if match := FUNCTION.match(line):
            lines = result[match[1]] = []
        elif line:
            lines.append(line)
    return result


def test_kernels_contain_no_loop(functions):
    for name, lines in functions.items():
        if 'Tilted' in name:  # too large to unroll: loops of a fixed length
            continue
        code = [m for m in map(INSTRUCTION.match, lines) if m]
        following = [m[1] for m in code[1:]] + ['end']
        # Jumps to another function, such as sqrt, named on the next line.
        leaving = {
            m[1]
            for line, after in itertools.pairwise(lines)
            if (m := INSTRUCTION.match(line)) and RELOCATION.search(after)
        }
        graph = {}
        for (address, operation, operand), after in zip(
            (m.groups() for m in code), following, strict=True
        ):
            targets = set()
            if operation not in {'jmp', 'ret'}:
                targets.add(after)
            if operation.startswith('j') and address not in leaving:
                targets.add(operand.split()[0])
            graph[address] = targets
        try:
            TopologicalSorter(graph).prepare()
        except CycleError:
            pytest.fail(f'{name} contains a loop')


def called_from(functions: dict[str, list[str]], *, tilted: bool) -> set[str]:
    """Return the library functions that these kernels call."""
    return {
        m[1]
        for name, lines in functions.items()
        if ('Tilted' in name) == tilted
        for m in map(RELOCATION.search, lines)
        if m
    } - set(functions)


def test_kernels_call_only_elementary_functions(functions):
    # memset: arrays start with zeros, which costs the Galerkin bearing 3%.
    assert called_from(functions, tilted=False) == {
        'atan2',
        'exp',
        'memset',
        'sincos',
        'sqrt',
    }


def test_kernel_with_loops_calls_no_other_functions(functions):
    called = called_from(functions, tilted=True)
    # The bounds checks remain where an index is known only at run time.
    checks = {name for name in called if 'glibcxx_assert_fail' in name}
    assert called - checks == {'memcpy', 'memset', 'sincos', 'sqrt'}
