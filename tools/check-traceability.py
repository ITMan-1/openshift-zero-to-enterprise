#!/usr/bin/env python3
"""Check that the specification is consistent with itself.

Audit finding -> requirement -> acceptance test -> episode: every link of that chain
is written in a Markdown table. This script reads the tables and fails when a link is
missing or points at something that does not exist, or when a number quoted in the
README no longer matches the files.
"""
import glob
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REQ = r"(?:FR|NFR|SEC|RES|OBS|OPS)"
errors = []


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as handle:
        return handle.read()


def rows(text, first_cell):
    """Table rows whose first cell matches the pattern, as {column title: cell}.

    The tables do not all have the same columns, so each row is read with the
    header of its own table.
    """
    found, header = [], []
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            header = []
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not header:
            header = [cell.lower() for cell in cells]
        elif re.fullmatch(first_cell, cells[0]):
            found.append(dict(zip(header, cells)) | {"id": cells[0], "cells": cells})
    return found


def expand(text):
    """IDs in a cell, including the short form RES-05/06 -> RES-05, RES-06."""
    ids = set()
    for prefix, numbers in re.findall(rf"\b({REQ}|AT|E)-?(\d{{2}}(?:/\d{{2}})*)", text):
        for number in numbers.split("/"):
            ids.add(f"{prefix}{number}" if prefix == "E" else f"{prefix}-{number}")
    return ids


requirements = {r["id"]: {"finding": r.get("finding", ""), "tests": expand(r.get("test", ""))}
                for r in rows(read("docs/specification/02-requirements.md"), rf"{REQ}-\d{{2}}")}
tests = {r["id"]: expand(" ".join(r["cells"][2:])) for r in rows(read("tests/acceptance/README.md"), r"AT-\d{2}")}
episodes = {r["id"]: expand(" ".join(r["cells"][2:])) for r in rows(read("docs/episodes/README.md"), r"E\d{2}")}
adrs = [f for f in glob.glob(os.path.join(ROOT, "docs", "adr", "*.md")) if not f.endswith("README.md")]

# 1. The numbers quoted in the README.
readme = read("README.md")
for label, actual in (("requirements", len(requirements)), ("acceptance tests", len(tests)),
                      ("architecture decision records", len(adrs)), ("episodes", len(episodes))):
    quoted = re.search(rf"(\d+) {label}", readme)
    if not quoted:
        errors.append(f"README.md no longer quotes the number of {label}")
    elif int(quoted.group(1)) != actual:
        errors.append(f"README.md says {quoted.group(1)} {label}, the files contain {actual}")

# 2. A requirement only refers to acceptance tests that exist.
for req, data in sorted(requirements.items()):
    for test in sorted(data["tests"] - set(tests)):
        errors.append(f"{req} refers to {test}, which is not in tests/acceptance/README.md")
untested = sorted(req for req, data in requirements.items() if not data["tests"])

# 3. Every acceptance test proves a requirement and is delivered by an episode that exists.
proven = set().union(*(d["tests"] for d in requirements.values()))
for test, in_episodes in sorted(tests.items()):
    if test not in proven:
        errors.append(f"{test} proves no requirement")
    if not in_episodes:
        errors.append(f"{test} is delivered by no episode")
    for episode in sorted(in_episodes - set(episodes)):
        errors.append(f"{test} refers to {episode}, which is not in docs/episodes/README.md")

# 4. Every audit finding is answered by a requirement.
findings = set(re.findall(r"\bF[1-7]\b", " ".join(d["finding"] for d in requirements.values())))
for finding in sorted({f"F{n}" for n in range(1, 8)} - findings):
    errors.append(f"audit finding {finding} is answered by no requirement")

# 5. The episode plan only refers to requirements and tests that exist.
for episode, refs in sorted(episodes.items()):
    for ref in sorted(refs):
        known = tests if ref.startswith("AT-") else episodes if ref.startswith("E") else requirements
        if ref not in known:
            errors.append(f"{episode} refers to {ref}, which does not exist")

for error in errors:
    print(f"ERROR {error}")
print(f"{len(requirements)} requirements, {len(tests)} acceptance tests, {len(adrs)} decision records, "
      f"{len(episodes)} episodes, {len(findings)} audit findings: {len(errors)} problem(s)")
if untested:
    print(f"note: {len(untested)} requirements have no acceptance test of their own: {', '.join(untested)}")
sys.exit(1 if errors else 0)
