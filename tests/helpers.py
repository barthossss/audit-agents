import tempfile
from pathlib import Path

from auditor import inventory, static_checks


def scan_files(files: dict[str, str | bytes]):
    """Write a tiny repo in a temp dir and run the deterministic pre-scan on it."""
    root = Path(tempfile.mkdtemp(prefix="audit_test_"))
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.write_bytes if isinstance(content, bytes) else p.write_text)(content)
    return root, static_checks.run(root, inventory.scan(root))


def rules(findings, rel=None):
    return {f["rule"] for f in findings if rel is None or f["file"] == rel}
