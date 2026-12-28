#!/usr/bin/env python3
"""Build + validate the minimal examples. Exit 0 only if all pass."""
import os, sys, subprocess, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
EXAMPLES = os.path.join(ROOT, "examples")
VALIDATE = os.path.join(SCRIPTS, "validate_sb3.py")

def run(cmd, cwd=None):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr.strip(), file=sys.stderr)
        return False
    return True

def main():
    ok = True
    builds = sorted(glob.glob(os.path.join(EXAMPLES, "*", "build_game.py")))
    if not builds:
        print("no examples found", file=sys.stderr)
        return 1
    for build in builds:
        name = os.path.basename(os.path.dirname(build))
        print(f"\n=== {name} ===")
        if not run([sys.executable, build], cwd=os.path.dirname(build)):
            ok = False
            continue
        sb3s = glob.glob(os.path.join(os.path.dirname(build), "*.sb3"))
        if not sb3s:
            print(f"FAIL: no .sb3 produced by {name}", file=sys.stderr)
            ok = False
            continue
        for sb3 in sb3s:
            if not run([sys.executable, VALIDATE, sb3]):
                ok = False
    print("\n" + ("ALL PASS" if ok else "SOME FAILED"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
