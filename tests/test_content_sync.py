import json
from pathlib import Path

from scripts.sync_curriculum import parse_frontmatter, parse_sections


def test_frontmatter_reads_lesson_metadata_and_objectives():
    source = """---
id: sample-lesson
title: Sample Lesson
domain: vapt
level: foundation
objectives:
  - Explain the trust boundary.
  - Document a safe review.
---

# Sample Lesson

## Purpose

A short lesson summary.

## 1. Review

Review the documented control.
"""
    metadata, body = parse_frontmatter(source)
    assert metadata["id"] == "sample-lesson"
    assert metadata["objectives"] == [
        "Explain the trust boundary.",
        "Document a safe review.",
    ]
    assert "A short lesson summary." in body


def test_section_parser_keeps_lesson_sections_and_extracts_takeaways():
    body = """## Purpose

This is the summary paragraph.

## 1. Review

Check the documented baseline.

## Key takeaways

- Keep evidence minimal.
- Confirm authorization.

## Completion criteria

You can explain the review process.
"""
    summary, sections, takeaways = parse_sections(body)
    assert summary == "This is the summary paragraph."
    assert sections[0] == {
        "title": "1. Review",
        "body": "Check the documented baseline.",
    }
    assert takeaways == ["Keep evidence minimal.", "Confirm authorization."]
