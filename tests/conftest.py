import os
import re
from pathlib import Path
from typing import Callable

import pytest
from playwright.sync_api import Page


@pytest.fixture
def capture_evidence(page: Page, request: pytest.FixtureRequest) -> Callable[[str], Path]:
    evidence_dir = Path(
        os.environ.get(
            "QA_EVIDENCE_DIR",
            Path(__file__).resolve().parents[1] / "workspace" / "evidence" / "manual",
        )
    )
    evidence_dir.mkdir(parents=True, exist_ok=True)
    test_name = re.sub(r"[^A-Za-z0-9_-]+", "_", request.node.name).strip("_")

    def capture(label: str) -> Path:
        safe_label = re.sub(r"[^A-Za-z0-9_-]+", "_", label).strip("_")
        path = evidence_dir / f"{test_name}_{safe_label}.png"
        page.screenshot(path=str(path), full_page=True)
        return path

    return capture
