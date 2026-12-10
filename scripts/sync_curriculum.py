#!/usr/bin/env python3
"""Generate backend lesson and assessment JSON from the canonical EOSP content repo."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def parse_frontmatter(markdown: str) -> tuple[dict[str, Any], str]:
    if not markdown.startswith("---\\n"):
        raise ValueError("Lesson is missing YAML frontmatter")
    try:
        _, raw, body = markdown.split("---", 2)
    except ValueError as exc:
        raise ValueError("Malformed lesson frontmatter") from exc

    metadata: dict[str, Any] = {}
    objectives: list[str] = []
    in_objectives = False
    for line in raw.strip().splitlines():
        if line.startswith("  - ") and in_objectives:
            objectives.append(line[4:].strip().strip('"').strip("'"))
            continue
        if line and not line.startswith(" "):
            key, separator, value = line.partition(":")
            if not separator:
                continue
            in_objectives = key == "objectives"
            if key == "objectives":
                metadata[key] = objectives
            elif value.strip():
                metadata[key] = value.strip().strip('"').strip("'")
    if "objectives" in metadata:
        metadata["objectives"] = objectives
    return metadata, body.strip()


def _plain_text(lines: list[str]) -> str:
    cleaned: list[str] = []
    for line in lines:
        value = line.strip()
        if not value:
            continue
        if value.startswith("|") and set(value.replace("|", "").replace("-", "").replace(":", "").strip()) == set():
            continue
        if value.startswith("|") and re.fullmatch(r"[| :\\-]+", value):
            continue
        value = re.sub(r"^#{1,6}\\s+", "", value)
        value = re.sub(r"^[-*+]\\s+", "• ", value)
        value = re.sub(r"^\\d+\\.\\s+", "• ", value)
        value = value.replace("|", " · ")
        value = re.sub(r"\\*\\*(.*?)\\*\\*", r"\\1", value)
        value = re.sub(r"\\*(.*?)\\*", r"\\1", value)
        value = re.sub(r"`([^`]+)`", r"\\1", value)
        cleaned.append(value)
    return "\\n".join(cleaned)


def parse_sections(body: str) -> tuple[str, list[dict[str, str]], list[str]]:
    chunks: list[tuple[str, list[str]]] = []
    current_title = "Overview"
    current_lines: list[str] = []
    for line in body.splitlines():
        heading = re.match(r"^##\\s+(.+)$", line)
        if heading:
            if current_lines:
                chunks.append((current_title, current_lines))
            current_title = heading.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)
    if current_lines:
        chunks.append((current_title, current_lines))

    intro_titles = {"purpose", "introduction", "why this module matters", "why apis need security review"}
    intro_text = ""
    for title, lines in chunks:
        if title.lower() in intro_titles:
            intro_text = _plain_text(lines)
            break
    if not intro_text and chunks:
        intro_text = _plain_text(chunks[0][1])
    summary = next((part.strip() for part in re.split(r"\\n\\s*\\n", intro_text) if part.strip()), intro_text)
    summary = summary[:1200]

    sections = []
    for title, lines in chunks:
        if title.lower() in intro_titles or title.lower() == "learning objectives":
            continue
        text = _plain_text(lines)
        if text:
            sections.append({"title": title, "body": text})

    key_takeaways: list[str] = []
    for title, lines in chunks:
        if title.lower() == "key takeaways":
            key_takeaways = [line.strip().lstrip("-* ").strip() for line in lines if re.match(r"^\\s*[-*+]\\s+", line)]
            break
    if not key_takeaways:
        for title, lines in chunks:
            if title.lower() == "completion criteria":
                value = _plain_text(lines)
                key_takeaways = [part.strip() for part in re.split(r"\\n+", value) if part.strip()]
                break
    return summary, sections, key_takeaways


def build_content(content_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    curriculum_dir = content_dir / "curriculum"
    modules_doc = json.loads((curriculum_dir / "modules.json").read_text(encoding="utf-8"))
    manifest = json.loads((curriculum_dir / "lesson-index.json").read_text(encoding="utf-8"))
    assessments_path = content_dir / "assessments" / "all-module-assessments.json"
    assessments = json.loads(assessments_path.read_text(encoding="utf-8"))
    modules_by_id = {item["id"]: item for item in modules_doc["modules"]}

    if len(manifest["modules"]) != len(modules_by_id):
        raise ValueError("Lesson index and module catalogue counts do not match")
    if set(assessments) != set(modules_by_id):
        raise ValueError("Every module must have exactly one assessment")

    generated_modules = []
    for item in manifest["modules"]:
        module_id = item["module_id"]
        if module_id not in modules_by_id:
            raise ValueError(f"Lesson index references unknown module: {module_id}")
        module = modules_by_id[module_id]
        lesson_path = content_dir / item["lesson_path"]
        if not lesson_path.is_file():
            raise ValueError(f"Lesson file does not exist: {item['lesson_path']}")
        metadata, markdown_body = parse_frontmatter(lesson_path.read_text(encoding="utf-8"))
        for field in ("id", "title", "domain", "level"):
            if metadata.get(field) != module.get(field):
                raise ValueError(f"{module_id}: frontmatter {field} does not match modules.json")
        if not metadata.get("objectives"):
            raise ValueError(f"{module_id}: lesson objectives are missing")
        summary, sections, takeaways = parse_sections(markdown_body)
        if not summary or not sections:
            raise ValueError(f"{module_id}: lesson body did not produce summary and sections")
        if not takeaways:
            takeaways = metadata["objectives"][:4]

        generated_modules.append({
            "id": module_id,
            "domain": module["domain"],
            "title": module["title"],
            "level": module["level"],
            "objectives": metadata["objectives"],
            "lesson": {"summary": summary, "sections": sections, "takeaways": takeaways},
        })

    catalog = {
        "version": modules_doc.get("version", "1.0.0"),
        "source": "Learning-No/CyberSec-Enterprise-Content",
        "source_version": manifest.get("version", "unknown"),
        "modules": generated_modules,
    }
    for module_id, assessment in assessments.items():
        if assessment.get("pass_mark") != 75 or len(assessment.get("questions", [])) < 4:
            raise ValueError(f"{module_id}: assessment does not meet the publishing rules")
        for question in assessment["questions"]:
            if question.get("answer") not in question.get("choices", []):
                raise ValueError(f"{module_id}: assessment answer is not one of its choices")
    return catalog, assessments


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--content-dir", type=Path, required=True, help="Path to a checkout of CyberSec-Enterprise-Content")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "app" / "content")
    parser.add_argument("--check", action="store_true", help="Fail if generated files differ; do not write")
    args = parser.parse_args()

    catalog, assessments = build_content(args.content_dir)
    outputs = {
        args.output_dir / "catalog.json": json.dumps(catalog, indent=2, ensure_ascii=False) + "\\n",
        args.output_dir / "assessments.json": json.dumps(assessments, indent=2, ensure_ascii=False) + "\\n",
    }
    stale = []
    for path, expected in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                stale.append(str(path))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")
            print(f"Updated {path}")
    if stale:
        print("Generated content is out of date: " + ", ".join(stale), file=sys.stderr)
        return 1
    if args.check:
        print("Backend curriculum files match the canonical content repository.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
