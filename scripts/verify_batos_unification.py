import subprocess
import sys

import batos


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


assert callable(batos.segment)
assert "segment" in batos.__all__
run([sys.executable, "-m", "compileall", "-q", "src"])
run(["ruff", "check", "."])
run(["pytest", "-q"])
print("Unified BA-TOS API validation passed.")
