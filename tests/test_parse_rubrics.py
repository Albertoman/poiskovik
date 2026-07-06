import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.csv_utils import parse_rubrics


def test_parse_rubrics():
    assert parse_rubrics("['VK-1', 'VK-2']") == ["VK-1", "VK-2"]


def test_parse_bad_rubrics():
    assert parse_rubrics("") == []
