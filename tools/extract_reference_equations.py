"""Evaluate the 2014 equations of the symmetric rotor in some states.

Usage: mise exec -- uv run python tools/extract_reference_equations.py

Writes `tests/reference/symmetric_2014_equations.csv`: the right-hand side,
its derivatives with respect to the states (row by row) and with respect to the
speed. Needs the 2014 code in `archive/`, which is not in the repository.
"""

import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
SOURCE = ROOT / 'archive' / 'impedance' / 'align' / 'impedance.c'
OUTPUT = ROOT / 'tests' / 'reference' / 'symmetric_2014_equations.csv'

# What the 2014 code needs of AUTO.
HEADER = """
#include <cmath>
#include <cstdio>
#include <cstdlib>
using std::fabs, std::sqrt;
typedef int integer;
typedef double doublereal;
#define ARRAY2D(array, i, j) array[(i) + (j) * array##_dim1]
inline double getp(const char *, int, const double *) { return 0; }
"""
DRIVER = """
#include "impedance.c"
#include <random>
int main() {
  std::mt19937 random(2014);
  std::uniform_real_distribution<double> unit(0, 1);
  printf("u1,u2,u3,u4,u5,u6,speed,load,unbalance,kappa");
  for (int i = 1; i <= 6; ++i) printf(",f%d", i);
  for (int i = 1; i <= 6; ++i)
    for (int j = 1; j <= 6; ++j) printf(",f%d_u%d", i, j);
  for (int i = 1; i <= 6; ++i) printf(",f%d_speed", i);
  printf("\\n");
  for (int n = 0; n < 20; ++n) {
    const double e = 0.95 * unit(random), g = 2 * M_PI * unit(random);
    const double phase = 2 * M_PI * unit(random);
    const double u[] = {e * cos(g), 2 * unit(random) - 1, e * sin(g),
                        2 * unit(random) - 1, sin(phase), cos(phase)};
    const double par[] = {5 * unit(random), 0.5 + 7.5 * unit(random),
                          0.6 * unit(random), 0.5};
    double f[6], dfdu[36], dfdp[24];
    func(6, u, nullptr, par, 2, f, dfdu, dfdp);
    for (double x : u) printf("%.17g,", x);
    for (double x : par) printf("%.17g,", x);
    for (double x : f) printf("%.17g,", x);
    for (int i = 0; i < 6; ++i)
      for (int j = 0; j < 6; ++j) printf("%.17g,", dfdu[i + 6 * j]);
    for (int i = 0; i < 6; ++i) printf("%.17g%c", dfdp[i], i < 5 ? ',' : '\\n');
  }
}
"""


def main() -> None:
    """Compile the 2014 code with a driver and store what it prints."""
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        (work / 'auto_f2c.h').write_text(HEADER, encoding='utf-8')
        (work / 'driver.cpp').write_text(DRIVER, encoding='utf-8')
        program = work / 'driver'
        subprocess.run(
            [
                'g++', '-w', '-fpermissive', '-static-libstdc++',
                f'-I{work}', f'-I{SOURCE.parent}',
                work / 'driver.cpp', '-o', program,
            ],
            check=True,
        )  # fmt: skip
        result = subprocess.run(
            [program], check=True, capture_output=True, text=True
        )
    OUTPUT.write_text(result.stdout, encoding='utf-8')


if __name__ == '__main__':
    main()
