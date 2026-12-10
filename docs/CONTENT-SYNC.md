# Canonical curriculum synchronization

The canonical source for EOSP lesson content and knowledge checks is the
[CyberSec-Enterprise-Content](https://github.com/Learning-No/CyberSec-Enterprise-Content)
repository. The backend keeps generated JSON snapshots so API requests do not
depend on a live GitHub connection.

## Sync after content changes

Clone both repositories side by side:

```text
workspace/
  CyberSec-Enterprise-Backend/
  CyberSec-Enterprise-Content/
```

From the backend repository root, run:

```bash
python scripts/sync_curriculum.py --content-dir ../CyberSec-Enterprise-Content
pytest -q
```

Review the generated changes in `app/content/catalog.json` and
`app/content/assessments.json`, then commit them with the backend change.
The script validates the module manifest, lesson metadata, and assessment
answer structure before writing either output.

To verify that generated snapshots are current without changing files:

```bash
python scripts/sync_curriculum.py --content-dir ../CyberSec-Enterprise-Content --check
```

## Publishing boundaries

- Content files are reviewed and merged in the Content repository first.
- Backend JSON is generated from the merged Content `main` branch.
- Assessment answers and explanations remain server-side. The API response
  exposes question prompts and choices only.
- The frontend consumes the backend API; it must not load private answer keys.
- Never put credentials, personal records, or real production evidence in
  lesson examples.
