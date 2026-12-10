import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "app" / "content" / "catalog.json"

def test_catalog_has_four_domains_and_sixteen_unique_modules():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    modules = catalog["modules"]
    assert len(modules) == 16
    assert len({module["id"] for module in modules}) == 16
    assert {module["domain"] for module in modules} == {"vapt", "enterprise", "red-team", "ai-security"}

def test_every_module_has_learning_content():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    for module in catalog["modules"]:
        assert module["title"]
        assert module["objectives"]
        assert module["lesson"]["summary"]
        assert module["lesson"]["sections"]
        assert module["lesson"]["takeaways"]
