#!/usr/bin/env python3
"""Sync README.md solved checkboxes and progress badges from LeetHub v2 folders."""

from __future__ import annotations

import re
import sys
from pathlib import Path

FOLDER_RE = re.compile(r"^\d{4}-(.+)$")
URL_SLUG_RE = re.compile(r"leetcode\.com/problems/([^/)\s]+)/?", re.IGNORECASE)
CHECKBOX_RE = re.compile(r"\[([ xX])\]")
PROGRESS_BLOCK_RE = re.compile(
    r"(<!-- PROGRESS_START -->\r?\n)(.*?)(\r?\n<!-- PROGRESS_END -->)",
    re.DOTALL,
)
FOOTER_SENTINEL = "<!---LeetCode Topics Start-->"


def get_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def normalize_slug(title: str) -> str:
    cleaned = re.sub(r"[*`]", "", title).strip().lower()
    cleaned = cleaned.replace("&", "and")
    cleaned = re.sub(r"[^a-z0-9]+", "-", cleaned)
    return cleaned.strip("-")


def scan_solved_folders(repo_root: Path) -> dict[str, str]:
    """Return mapping of lowercase slug -> folder name for all ####-slug dirs."""
    solved: dict[str, str] = {}
    for entry in sorted(repo_root.iterdir()):
        if not entry.is_dir():
            continue
        match = FOLDER_RE.match(entry.name)
        if match:
            slug = match.group(1).strip().lower()
            solved[slug] = entry.name
    return solved


def build_badges(
    total_solved: int,
    notebook_logged: int,
    m1_solved: int,
    m2_solved: int,
    m3_solved: int,
) -> str:
    pct = f"{(total_solved / 450) * 100:.1f}"
    return "\n".join(
        [
            f"[![Total Solved](https://img.shields.io/badge/Total%20Solved-{total_solved}%20%2F%20450%20({pct}%25)-blue.svg)]()",
            f"[![Notebook Logged](https://img.shields.io/badge/Notebook%20Logged-{notebook_logged}%20%2F%20450-purple.svg)]()",
            f"[![Milestone 1](https://img.shields.io/badge/Milestone%201-{m1_solved}%20%2F%20150-orange.svg)]()",
            f"[![Milestone 2](https://img.shields.io/badge/Milestone%202-{m2_solved}%20%2F%20150-yellow.svg)]()",
            f"[![Milestone 3](https://img.shields.io/badge/Milestone%203-{m3_solved}%20%2F%20150-green.svg)]()",
        ]
    )


def sync_readme(repo_root: Path) -> bool:
    readme_path = repo_root / "README.md"
    if not readme_path.is_file():
        print(f"Error: README.md not found at {readme_path}", file=sys.stderr)
        sys.exit(1)

    original = readme_path.read_text(encoding="utf-8")
    solved_folders = scan_solved_folders(repo_root)
    solved_slugs = set(solved_folders.keys())

    # Split at the LeetHub topics footer so it is never touched
    footer_idx = original.find(FOOTER_SENTINEL)
    if footer_idx != -1:
        body = original[:footer_idx]
        footer = original[footer_idx:]
    else:
        body = original
        footer = ""

    lines = body.splitlines(keepends=True)
    new_lines: list[str] = []

    m1_solved = 0
    m2_solved = 0
    m3_solved = 0
    notebook_logged = 0
    newly_checked = 0
    rows_seen = 0
    matched_slugs: set[str] = set()

    for line in lines:
        if not line.lstrip().startswith("|"):
            new_lines.append(line)
            continue

        ending = ""
        if line.endswith("\r\n"):
            ending = "\r\n"
            raw = line[:-2]
        elif line.endswith("\n"):
            ending = "\n"
            raw = line[:-1]
        else:
            raw = line

        parts = raw.split("|")
        # Expect 7 columns -> 9 parts (leading & trailing empty strings)
        if len(parts) != 9 or parts[0].strip() != "" or parts[8].strip() != "":
            new_lines.append(line)
            continue

        num_str = parts[1].strip()
        if not num_str.isdigit():
            new_lines.append(line)
            continue

        num = int(num_str)
        if not (1 <= num <= 450):
            new_lines.append(line)
            continue

        cb_match = CHECKBOX_RE.search(parts[6])
        if not cb_match:
            new_lines.append(line)
            continue

        rows_seen += 1

        # Match URL slug first, then fall back to normalized Problem title slug
        url_match = URL_SLUG_RE.search(parts[5])
        url_slug = url_match.group(1).strip().lower() if url_match else ""
        title_slug = normalize_slug(parts[3])

        matched_slug: str | None = None
        if url_slug and url_slug in solved_slugs:
            matched_slug = url_slug
        elif title_slug and title_slug in solved_slugs:
            matched_slug = title_slug

        current_mark = cb_match.group(1)
        is_checked = current_mark.lower() == "x"

        if matched_slug is not None:
            matched_slugs.add(matched_slug)
            if not is_checked:
                # Only flip [ ] -> [x], never overwrite existing [x] or Notebook column
                start, end = cb_match.span()
                parts[6] = parts[6][:start] + "[x]" + parts[6][end:]
                is_checked = True
                newly_checked += 1

        if is_checked:
            if 1 <= num <= 150:
                m1_solved += 1
            elif 151 <= num <= 300:
                m2_solved += 1
            elif 301 <= num <= 450:
                m3_solved += 1

        notebook_entry = parts[7].strip()
        if notebook_entry and notebook_entry != "-":
            notebook_logged += 1

        new_lines.append("|".join(parts) + ending)

    total_solved = m1_solved + m2_solved + m3_solved
    updated_body = "".join(new_lines)

    badge_block = build_badges(
        total_solved=total_solved,
        notebook_logged=notebook_logged,
        m1_solved=m1_solved,
        m2_solved=m2_solved,
        m3_solved=m3_solved,
    )

    if not PROGRESS_BLOCK_RE.search(updated_body):
        print(
            "Error: <!-- PROGRESS_START --> / <!-- PROGRESS_END --> markers not found.",
            file=sys.stderr,
        )
        sys.exit(1)

    updated_body = PROGRESS_BLOCK_RE.sub(
        lambda m: f"{m.group(1)}{badge_block}{m.group(3)}",
        updated_body,
        count=1,
    )

    updated = updated_body + footer
    unmatched = sorted(
        solved_folders[s] for s in solved_slugs if s not in matched_slugs
    )

    print(
        f"Scanned {len(solved_folders)} solved folder(s), {rows_seen} README row(s)."
    )
    print(
        f"Counts -> Total Solved: {total_solved}/450 | Notebook Logged: {notebook_logged}/450 | "
        f"M1: {m1_solved}/150 | M2: {m2_solved}/150 | M3: {m3_solved}/150 | "
        f"Newly Checked: {newly_checked}"
    )
    if unmatched:
        print(f"Unmatched folder(s) ({len(unmatched)}): {', '.join(unmatched)}")

    if updated != original:
        readme_path.write_text(updated, encoding="utf-8")
        print("README.md updated.")
        return True

    print("README.md already up to date (no changes).")
    return False


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else get_repo_root()
    sync_readme(root)
