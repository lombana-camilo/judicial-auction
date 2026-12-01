import json
import logging
from typing import Any

from scrapy.http import Response


def parse_filter_json(
    response: Response, logger: logging.LoggerAdapter | logging.Logger
) -> dict[str, Any]:
    """The portal's filter endpoint answers JSON, or an HTML page when the session expired or it
    failed. Returns an empty result for anything that is not a JSON object, and logs why."""
    try:
        data = json.loads(response.text)
    except ValueError:
        content_type = (response.headers.get(b"Content-Type") or b"").decode()
        logger.error(f"Expected JSON from {response.url}, got {content_type or 'unknown content'}.")
        return {}
    if not isinstance(data, dict):
        logger.error(f"Expected a JSON object from {response.url}, got {type(data).__name__}.")
        return {}
    return data
