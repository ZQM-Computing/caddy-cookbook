#!/usr/bin/env python3
"""Parse a small Caddyfile fixture into site and directives.

Offline pattern from the ZQM Computing cookbook series. Uses bundled sample
data only: no credentials, network calls, or upstream tool binaries.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

SAMPLE: Any = ["example.test {", "  respond ok", "}"]


def pattern(data: Any) -> dict:
    """Return a flat, JSON-serializable record from the sample input."""
    lines = [line.strip() for line in data]
    site = lines[0].split("{")[0].strip()
    directives = [line for line in lines[1:-1] if line]
    return {"site": site, "directives": directives}


if __name__ == "__main__":
    print(json.dumps(pattern(SAMPLE), indent=2, sort_keys=True))
