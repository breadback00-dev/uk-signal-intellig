"""Extract structured metadata from issue markdown files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SOURCE_LINK_RE = re.compile(r"^- \[(?P<title>.+?)\]\((?P<url>https?://.+?)\)\s*$")


def _next_non_empty(lines: list[str], start_index: int) -> str:
    for idx in range(start_index + 1, len(lines)):
        value = lines[idx].strip()
        if value:
            return value
    return ""


def extract_issue_metadata(issue_path: Path) -> dict:
    lines = issue_path.read_text(encoding="utf-8").splitlines()
    issue_id = ""
    date = ""
    headline = ""
    clusters: list[dict] = []
    current_cluster_title = ""
    in_sources_section = False

    for idx, raw in enumerate(lines):
        line = raw.strip()
        if line.startswith("## Issue"):
            issue_id = line.replace("##", "").strip()
        elif line == "## Date":
            date = _next_non_empty(lines, idx)
        elif line == "## Headline":
            headline = _next_non_empty(lines, idx)
        elif line.startswith("### ") and not line.startswith("### Cluster"):
            current_cluster_title = line.replace("###", "").strip()
            clusters.append({"cluster_title": current_cluster_title, "sources": []})
            in_sources_section = False
        elif line == "#### Sources":
            in_sources_section = True
        elif line.startswith("#### ") and line != "#### Sources":
            in_sources_section = False
        elif in_sources_section and line.startswith("- ["):
            match = SOURCE_LINK_RE.match(line)
            if match and clusters:
                clusters[-1]["sources"].append(
                    {
                        "title": match.group("title"),
                        "url": match.group("url"),
                    }
                )

    all_sources: list[dict] = []
    seen_urls: set[str] = set()
    for cluster in clusters:
        for src in cluster["sources"]:
            if src["url"] not in seen_urls:
                all_sources.append(src)
                seen_urls.add(src["url"])

    return {
        "issue_file": str(issue_path.name),
        "issue_id": issue_id,
        "date": date,
        "headline": headline,
        "cluster_count": len(clusters),
        "source_count": len(all_sources),
        "clusters": clusters,
        "sources": all_sources,
    }


def extract_many(issue_paths: list[Path]) -> dict:
    issues = [extract_issue_metadata(path) for path in sorted(issue_paths)]
    all_sources: list[dict] = []
    seen = set()
    for issue in issues:
        for source in issue["sources"]:
            if source["url"] not in seen:
                all_sources.append(source)
                seen.add(source["url"])
    return {
        "issue_count": len(issues),
        "issues": issues,
        "source_count": len(all_sources),
        "sources": all_sources,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract metadata from issue markdown.")
    parser.add_argument("--issue", default="ISSUE_001.md", help="Path to issue markdown file.")
    parser.add_argument(
        "--issues-glob",
        default="",
        help="Glob pattern for multiple issue files, for example ISSUE_[0-9][0-9][0-9].md.",
    )
    parser.add_argument(
        "--out",
        default="data/processed/issue_extraction.json",
        help="Path to write extracted metadata JSON.",
    )
    args = parser.parse_args()

    if args.issues_glob:
        issue_paths = list(Path.cwd().glob(args.issues_glob))
        if not issue_paths:
            raise FileNotFoundError(f"No issue files matched glob: {args.issues_glob}")
        result = extract_many(issue_paths)
    else:
        issue_path = Path(args.issue)
        result = extract_issue_metadata(issue_path)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote extraction output: {out_path}")


if __name__ == "__main__":
    main()
