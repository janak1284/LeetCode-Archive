#!/usr/bin/env python3
"""
update_progress.py
Automatically updates progress in README.md by scanning solved LeetCode problem folders.
Compatible with LeetHub v2 directory naming conventions (e.g. 0001-two-sum, 0217-contains-duplicate).
"""

import os
import re
import sys

def get_repo_root():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(script_dir, "..", ".."))

def update_progress(repo_dir=None):
    if repo_dir is None:
        repo_dir = get_repo_root()
        
    readme_path = os.path.join(repo_dir, "README.md")
    if not os.path.exists(readme_path):
        print(f"Error: README.md not found at {readme_path}")
        sys.exit(1)
        
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Detect solved problem directories in the repository root
    solved_slugs = set()
    for item in os.listdir(repo_dir):
        item_path = os.path.join(repo_dir, item)
        if os.path.isdir(item_path) and not item.startswith("."):
            # Check if this folder follows LeetHub naming: e.g. 0001-two-sum
            m = re.match(r"^\d+-(.+)$", item)
            if m:
                slug = m.group(1).lower().strip()
                solved_slugs.add(slug)
            else:
                solved_slugs.add(item.lower().strip())
                
    print(f"Detected {len(solved_slugs)} solved problem folder(s): {solved_slugs}")

    # Regex to match each problem row in the table
    # Columns: | # | Date | Day | Phase | Category | Problem | Diff | Solution Link | Status |
    row_pattern = re.compile(
        r"^(\|\s*(\d+)\s*\|\s*`[^`]+`\s*\|\s*[^|]+\|\s*[^|]+\|\s*[^|]+\|\s*\*\*([^*]+)\*\*\s*\|\s*[^|]+\|\s*\[Solve Problem\]\(https://leetcode\.com/problems/([^/)]+)/?\)\s*\|\s*)(\[[ xX]\])(\s*\|)",
        re.MULTILINE
    )

    total_matched = 0
    newly_checked = 0
    total_rows = 0

    def replace_row(match):
        nonlocal total_matched, newly_checked, total_rows
        prefix = match.group(1)
        gid = int(match.group(2))
        title = match.group(3)
        slug = match.group(4).lower().strip()
        current_status = match.group(5)
        suffix = match.group(6)

        total_rows += 1
        is_solved = (slug in solved_slugs)

        if is_solved:
            total_matched += 1
            if "[ ]" in current_status:
                newly_checked += 1
            new_status = "[x]"
        else:
            new_status = current_status

        return f"{prefix}{new_status}{suffix}"

    updated_content = row_pattern.sub(replace_row, content)

    # Recalculate milestone and total counts
    m1_solved = len(re.findall(r"^\|\s*([1-9]|[1-9]\d|1[0-4]\d|150)\s*\|.*\|\s*\[x\]\s*\|", updated_content, re.MULTILINE))
    m2_solved = len(re.findall(r"^\|\s*(15[1-9]|1[6-9]\d|2\d\d|300)\s*\|.*\|\s*\[x\]\s*\|", updated_content, re.MULTILINE))
    m3_solved = len(re.findall(r"^\|\s*(30[1-9]|3[1-9]\d|4[0-4]\d|450)\s*\|.*\|\s*\[x\]\s*\|", updated_content, re.MULTILINE))
    total_solved = m1_solved + m2_solved + m3_solved
    pct = round((total_solved / 450) * 100, 1)

    # Update Shields.io progress badges
    badge_progress = f"[![Progress](https://img.shields.io/badge/Progress-{total_solved}%2F450%20({pct}%25)-blue.svg)]()"
    badge_m1 = f"[![Milestone 1](https://img.shields.io/badge/Milestone%201-{m1_solved}%2F150-orange.svg)]()"
    badge_m2 = f"[![Milestone 2](https://img.shields.io/badge/Milestone%202-{m2_solved}%2F150-yellow.svg)]()"
    badge_m3 = f"[![Milestone 3](https://img.shields.io/badge/Milestone%203-{m3_solved}%2F150-green.svg)]()"

    updated_content = re.sub(r"\[!\[Progress\]\(.*?\)\]\(\)", badge_progress, updated_content)
    updated_content = re.sub(r"\[!\[Milestone 1\]\(.*?\)\]\(\)", badge_m1, updated_content)
    updated_content = re.sub(r"\[!\[Milestone 2\]\(.*?\)\]\(\)", badge_m2, updated_content)
    updated_content = re.sub(r"\[!\[Milestone 3\]\(.*?\)\]\(\)", badge_m3, updated_content)

    if updated_content != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated_content)
        print(f"Successfully updated README.md: {total_solved}/450 solved (M1: {m1_solved}, M2: {m2_solved}, M3: {m3_solved}, +{newly_checked} new)")
        return True
    else:
        print(f"README.md is already up to date ({total_solved}/450 solved).")
        return False

if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else None
    update_progress(target_dir)
