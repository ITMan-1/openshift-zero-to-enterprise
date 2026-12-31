#!/usr/bin/env python3
"""Check every relative link and image in the Markdown files, including #anchors."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LINK = re.compile(r'(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)|\!\[[^\]]*\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"')


def slug(heading):
    heading = re.sub(r"<[^>]+>", "", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


def anchors(path):
    found, seen = set(), {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if match:
                name = slug(match.group(2))
                count = seen.get(name, 0)
                seen[name] = count + 1
                found.add(name if count == 0 else f"{name}-{count}")
    return found


files = subprocess.run(["git", "-C", ROOT, "ls-files", "*.md"], capture_output=True, text=True, check=True).stdout.split()
broken = total = 0
for file in files:
    path = os.path.join(ROOT, file)
    with open(path, encoding="utf-8") as handle:
        text = re.sub(r"```.*?```", "", handle.read(), flags=re.S)
    for match in LINK.finditer(text):
        url = next(group for group in match.groups() if group)
        if re.match(r"^(https?:|mailto:|#$)", url):
            continue
        total += 1
        target, _, fragment = url.partition("#")
        target_path = path if not target else os.path.normpath(os.path.join(os.path.dirname(path), target))
        if not os.path.exists(target_path):
            broken += 1
            print(f"ERROR {file}: {url} does not exist")
        elif fragment and target_path.endswith(".md") and fragment not in anchors(target_path):
            broken += 1
            print(f"ERROR {file}: no heading for {url}")
print(f"{len(files)} Markdown files, {total} relative links checked, {broken} broken")
sys.exit(1 if broken else 0)
