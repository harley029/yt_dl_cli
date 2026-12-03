""" Tests global settings  """

import warnings
from pathlib import Path
import pytest

warnings.filterwarnings(
    "ignore", category=RuntimeWarning, message="coroutine '.*' was never awaited"
)

@pytest.fixture(autouse=True, scope="session")
def ensure_links_txt():
    """Create links.txt for tests only if it does not already exist."""
    path = Path("links.txt")
    created_by_fixture = not path.exists()

    if created_by_fixture:
        path.write_text(
            "https://test.url/should/be/ignored\n",
            encoding="utf-8",
        )

    yield

    if created_by_fixture:
        path.unlink(missing_ok=True)
