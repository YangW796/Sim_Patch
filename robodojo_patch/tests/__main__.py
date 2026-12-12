"""Execute each test in a fresh process so Warp and USD state cannot leak."""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=("custom", "newton"))
    backend = parser.parse_args().backend
    root = Path(__file__).resolve().parent
    files = sorted((root / backend).glob("test_*.py"))
    if not files:
        parser.error(f"No tests found for {backend}")
    if not __debug__:
        parser.error("Tests require Python assertions")
    for path in files:
        module = f"tests.{backend}.{path.stem}"
        print(module, flush=True)
        subprocess.run([sys.executable, "-m", module], cwd=root.parent, check=True)
    subprocess.run(
        [sys.executable, "-m", "tests.test_reflections", backend], cwd=root.parent, check=True
    )
    print(f"{backend}: {len(files) + 1} checks passed")


if __name__ == "__main__":
    main()
