# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the replication_group and replication_group_info modules."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from typing import Any, Dict, Optional, Tuple

from ansible_collections.dellemc.objectscale.plugins.module_utils import utils


def connect_data_vpool(module: Any, has_client: bool, data_vpool_api_cls: Any) -> Optional[Tuple[Any, Any]]:
    """Create the DataVpool API client, or exit with failed=True.

    The caller passes its own client-availability flag and DataVpoolApi class
    so that each module keeps those names at module level.

    Returns:
        (api_client, data_vpool_api), or None after exiting.
    """
    if not has_client:
        module.exit_json(
            failed=True,
            msg="The objectscale_client Python package is required. "
                "Install it with: pip install pydantic urllib3 python-dateutil"
        )
        return None
    if data_vpool_api_cls is None:
        module.exit_json(
            failed=True,
            msg="ObjectScale DataVpool API client is unavailable. Rebuild/install objectscale_client."
        )
        return None
    try:
        api_client = utils.get_objectscale_connection(module.params)
        return api_client, data_vpool_api_cls(api_client)
    except Exception as e:
        module.exit_json(failed=True, msg="Failed to connect to ObjectScale: %s" % str(e))
        return None


def to_dict(response: Any) -> Dict[str, Any]:
    """Return an API response as a dict ({} when it is None or not convertible)."""
    if response is None:
        return {}
    if hasattr(response, 'to_dict'):
        return response.to_dict()
    if isinstance(response, dict):
        return response
    return {}


def get_replication_group(module: Any, data_vpool_api: Any, rg_id: str) -> Optional[Dict[str, Any]]:
    """Return the replication group with this id, or None when it does not exist."""
    try:
        response = data_vpool_api.data_service_vpool_service_get_data_service_store(id=rg_id)
        data = to_dict(response)
        # Some ObjectScale builds return an empty object (200) for unknown ids.
        # Normalize that to "not found" for idempotent absent/query behavior.
        if not data:
            return None
        if not data.get('id') and not data.get('name') and not data.get('description'):
            return None
        return data
    except Exception as e:
        status = getattr(e, 'status', None)
        if str(status) in ('404', '400'):
            return None
        error_msg = utils.determine_error(e)
        module.exit_json(failed=True, msg="Getting replication group %s failed with error: %s" % (rg_id, error_msg))
        return None
