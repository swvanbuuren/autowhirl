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


def test_kernels_call_only_elementary_functions(functions):
    called = {
        m[1]
        for lines in functions.values()
        for m in map(RELOCATION.search, lines)
        if m
    }
    # memset: arrays start with zeros, which costs the Galerkin bearing 3%.
    assert called - set(functions) == {
        'atan2',
        'exp',
        'memset',
        'sincos',
        'sqrt',
    }
