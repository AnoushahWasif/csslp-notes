from collections.abc import Callable
from pathlib import Path

import pytest

GLOSSARY = """# Glossary

## 1.1 Core concepts

### AAA protocols

- **RADIUS** (Remote Authentication Dial-In User Service): UDP; encrypts only the password.
- **OTP**: One-time password.
"""


@pytest.fixture(autouse=True)
def no_model(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tests that want the real model ask for it, so the rest give the same result everywhere."""
    monkeypatch.setenv("MODEL_DIR", str(tmp_path_factory.mktemp("models")))


@pytest.fixture
def write_notes(tmp_path: Path) -> Callable[..., Path]:
    def write(*domains: str, glossary: str = GLOSSARY) -> Path:
        (tmp_path / "domains").mkdir()
        for number, text in enumerate(domains, 1):
            file = tmp_path / "domains" / f"{number:02d}-domain.md"
            file.write_text(text, encoding="utf-8")
        (tmp_path / "glossary.md").write_text(glossary, encoding="utf-8")
        return tmp_path

    return write
