from pathlib import Path
from typing import List, Dict, Any
import json
from datetime import datetime


def generate_markdown_report(records: List[Dict[str, Any]], out_path: Path) -> None:
    lines = []
    lines.append("# Migration Report")
    lines.append(f"Generated: {datetime.utcnow().isoformat()}Z\n")
    for r in records:
        lines.append(f"## {r.get('file_name')}\n")
        lines.append(f"- Source: {r.get('source_dialect')}\n")
        lines.append(f"- Target: {r.get('target_dialect')}\n")
        lines.append(f"- Status: {r.get('status')}\n")
        if r.get("issues_found"):
            lines.append("- Issues:\n")
            for i in r.get("issues_found"):
                lines.append(f"  - {i}\n")
        lines.append("\n---\n")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_unresolved_issues(records: List[Dict[str, Any]], out_path: Path) -> None:
    unresolved = [r for r in records if r.get("issues_found")]
    out_path.write_text(json.dumps(unresolved, indent=2), encoding="utf-8")
