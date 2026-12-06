import json
from typing import Any


def _emit(event: dict[str, Any])->str:
    """Utility to convert event object into SSE-compatible string our frontend supports."""
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"