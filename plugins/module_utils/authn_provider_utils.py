# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the authn_provider and authn_provider_info modules."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import json
from typing import List, Optional

from ansible_collections.dellemc.objectscale.plugins.module_utils import utils

WRITE_ROLES = 'SECURITY_ADMIN'
READ_ROLES = 'SECURITY_ADMIN, SYSTEM_ADMIN or SYSTEM_MONITOR'


def api_error_message(error: Exception, server_urls: Optional[List[str]] = None,
                      required_roles: str = WRITE_ROLES) -> str:
    """Turn an exception from the generated client into an actionable message.

    ObjectScale puts the useful text in the response's 'details' field; 'description' alone is
    often generic ("Invalid parameter", "An unexpected error has occurred..."). Missing roles are
    reported as HTTP 500 with details "Insufficient permissions for user <name>." rather than 403.

    Args:
        error: Exception raised by the generated client (or any other exception).
        server_urls: Server URLs the request used; added to LDAP connectivity failures.
        required_roles: Roles named when the error is a permission error.

    Returns:
        The error message.
    """
    body = getattr(error, 'body', None)
    try:
        parsed = json.loads(body) if body else None
    except (TypeError, ValueError):
        parsed = None
    if not isinstance(parsed, dict):
        return utils.determine_error(error)
    msg = parsed.get('description') or str(body)
    details = parsed.get('details')
    if details:
        msg = '%s: %s' % (msg, details)
        if server_urls and 'Connection to LDAP server' in details:
            msg += (" Check that ObjectScale can reach server_urls %s (scheme, host and port), "
                    "or set disable=true to skip the connectivity test." % server_urls)
    if str(getattr(error, 'status', '')) == '403' or 'Insufficient permissions' in (details or ''):
        msg = 'Operation requires %s role. API error: %s' % (required_roles, msg)
    return msg
