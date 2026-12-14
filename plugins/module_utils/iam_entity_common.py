# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the IAM modules that act on a user, group or role.

Used by iam_inline_policy, iam_inline_policy_info, iam_policy_attachment and
iam_policy_attachment_info.
"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from ansible_collections.dellemc.objectscale.plugins.module_utils import utils

ENTITY_NAME_PARAMS = ['user_name', 'group_name', 'role_name']
NO_CLIENT_MSG = ("The objectscale_client Python package is required. "
                 "Install it with: pip install pydantic urllib3 python-dateutil")
NO_ENTITY_MSG = "One of user_name, group_name, or role_name is required."


def entity_info_parameters():
    """Argument spec shared by the info modules: a namespace and one entity name."""
    spec = {'namespace': {'type': 'str', 'required': True}}
    spec.update({name: {'type': 'str', 'required': False, 'default': None} for name in ENTITY_NAME_PARAMS})
    return spec


def connect_iam(module, has_client, iam_api_cls, fail):
    """Create the IAM API client, or call ``fail(msg)``.

    The caller passes its own client-availability flag and IamApi class so
    that each module keeps those names at module level.

    Returns:
        (api_client, iam_api), or None after calling ``fail``.
    """
    if not has_client:
        fail(NO_CLIENT_MSG)
        return None
    try:
        api_client = utils.get_objectscale_connection(module.params)
        return api_client, iam_api_cls(api_client)
    except Exception as e:
        fail("Failed to connect to ObjectScale: %s" % str(e))
        return None


def determine_entity(params, fail):
    """Return (entity_type, entity_name) from the module parameters.

    Calls ``fail(msg)`` and returns ('', '') when no entity name is set.
    """
    for name in ENTITY_NAME_PARAMS:
        if params.get(name):
            return name[:-len('_name')], params[name]
    fail(NO_ENTITY_MSG)
    return '', ''
