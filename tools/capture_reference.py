#!/usr/bin/env python
"""Capture the deterministic reference screenshot from the solution."""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify as V


def main():
    srv = V.serve(V.SOL, V.PORT)
    prof = tempfile.mkdtemp(prefix="weather_ref_")
    br = None
    try:
        br = V.Browser(prof)
        br.viewport(1440, 900)
        br.go("http://127.0.0.1:%d/index.html" % V.PORT)
        os.makedirs(V.DESIGN, exist_ok=True)
        os.makedirs(V.EVID, exist_ok=True)
        sha = br.shot(os.path.join(V.DESIGN, "reference.png"))
        print("reference.png sha256", sha)
    finally:
        if br:
            br.close()
        srv.shutdown()
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == "__main__":
    main()
