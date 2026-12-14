# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Readable messages from ObjectScale API errors, shared by the API wrappers."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import json
import re

MAX_SERVER_TEXT = 200


def api_error_message(error: Exception) -> str:
    """Extracts a readable message from an API error body (JSON, XML or text)."""
    body = getattr(error, 'body', None)
    if not body:
        return str(error)
    try:
        payload = json.loads(body)
        if isinstance(payload, dict):
            return str(payload.get('description') or payload.get('message') or body)
        return str(body)
    except ValueError:
        pass
    description = re.search(r'<description>(.*?)</description>', body, re.DOTALL)
    if description:
        details = re.search(r'<details>(.*?)</details>', body, re.DOTALL)
        return f"{description.group(1).strip()}: {details.group(1).strip()}" if details else description.group(1).strip()
    return str(body)


def one_line(text: str, limit: int = MAX_SERVER_TEXT) -> str:
    """Server text as one printable line of at most ``limit`` characters."""
    text = re.sub(r'\s+', ' ', ''.join(c if c.isprintable() or c.isspace() else ' ' for c in str(text))).strip()
    return text if len(text) <= limit else text[:limit - 3].rstrip() + '...'


def permission_reason(error: Exception) -> str:
    """The server's "insufficient permissions" reason as one line, or '' for any other error."""
    body = getattr(error, 'body', None)
    if not body:
        return ''
    details = ''
    try:
        payload = json.loads(body)
        details = payload.get('details') if isinstance(payload, dict) else ''
    except ValueError:
        found = re.search(r'<details>(.*?)</details>', str(body), re.DOTALL)
        details = found.group(1) if found else ''
    return one_line(details) if details and 'insufficient permissions' in str(details).lower() else ''
