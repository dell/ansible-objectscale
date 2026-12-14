# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the iam_user_access_key and iam_user_access_key_info modules."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from ansible_collections.dellemc.objectscale.plugins.module_utils import utils


def exit_failed(module, msg, **extra):
    """Exit the module with a failure using exit_json(failed=True), never fail_json."""
    payload = {'changed': False, 'failed': True, 'msg': msg}
    payload.update(extra)
    module.exit_json(**payload)


def connect_iam(module, has_client, iam_api_cls, fail):
    """Create the IAM API client, or fail with a clear message.

    The caller passes its own client-availability flag and IamApi class so
    that each module keeps those names at module level.

    Returns:
        (api_client, iam_api), or None after calling ``fail``.
    """
    if not has_client:
        fail(
            "The objectscale_client Python package is required but was not found. "
            "Install it with: pip install pydantic urllib3 python-dateutil, "
            "and regenerate the client with 'make build_client'."
        )
        return None
    try:
        api_client = utils.get_objectscale_connection(module.params)
        return api_client, iam_api_cls(api_client)
    except Exception as e:
        fail(
            "Failed to connect to ObjectScale management endpoint '%s:%s'. "
            "Verify hostname, port, credentials, and network connectivity. "
            "Underlying error: %s" % (
                module.params.get('objectscale_host'),
                module.params.get('objectscale_port'),
                str(e),
            )
        )
        return None


def list_access_keys(iam_api, namespace, user_name, fail):
    """List all access keys for a user, following pagination markers.

    Returns:
        A list of dicts with AccessKeyId/UserName/Status/CreateDate, or None
        after calling ``fail``.
    """
    try:
        all_keys = []
        marker = None
        while True:
            kwargs = {'user_name': user_name, 'x_emc_namespace': namespace}
            if marker:
                kwargs['marker'] = marker
            response = iam_api.iam_service_list_access_keys(**kwargs)
            result = response.to_dict()
            list_result = result.get('ListAccessKeysResult') or {}
            keys = list_result.get('AccessKeyMetadata') or []
            all_keys.extend(keys)
            if list_result.get('IsTruncated'):
                marker = list_result.get('Marker')
            else:
                break
        return all_keys
    except Exception as e:
        error_msg = utils.determine_error(e)
        fail(
            "Failed to list access keys for user '%s' in namespace '%s'. "
            "Verify that the user exists and that the caller has "
            "iam:ListAccessKeys permission. Underlying error: %s" % (
                user_name, namespace, error_msg,
            )
        )
        return None
