""" Tests global settings  """

import warnings
from pathlib import Path
import pytest

warnings.filterwarnings(
    "ignore", category=RuntimeWarning, message="coroutine '.*' was never awaited"
)

@pytest.fixture(autouse=True, scope="session")
def ensure_links_txt():
    """Ensure links.txt exists during the test session and remove it afterward."""
    path = Path("links.txt")
    if not path.exists():
        path.write_text("https://test.url/should/be/ignored\n")
    yield
    if path.exists():
        path.unlink()
