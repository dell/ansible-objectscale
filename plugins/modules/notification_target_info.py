#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for querying ObjectScale webhook notification targets"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: notification_target_info

version_added: '1.1.0'

short_description: Query webhook notification targets on Dell ObjectScale

description:
- Retrieves webhook notification target configuration through the
  C(/rest/v1/object-webhook-targets) REST API, for inventory, audit and conditional logic in
  playbooks.
- With I(name) set, returns at most one target. Without it, returns every target in
  I(namespace), optionally filtered by I(prefix) and paginated with I(limit)/I(marker).
- I(auth_token) and I(ca_certificate) are never returned by the API; only the
  I(auth_token_set)/I(ca_certificate_set) booleans are.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
- dellemc.objectscale.objectscale

attributes:
  check_mode:
    description: Can run in C(check_mode) and return changed status prediction without modifying target.
    support: full
    details:
    - This is a read-only module; it never reports C(changed=true) and behaves identically in
      and out of check mode.

options:
  name:
    description:
    - Name of a single webhook notification target to retrieve.
    - When omitted, every target in I(namespace) (matching I(prefix) if given) is returned.
    type: str
  namespace:
    description:
    - ObjectScale namespace to query. Sent as the C(x-emc-namespace) header.
    type: str
    required: true
  prefix:
    description:
    - Case-sensitive name prefix to filter the list by. Ignored when I(name) is set.
    - The module appends a trailing C(*) if not already present — the API rejects a bare prefix
      without the wildcard (verified against a live array).
    type: str
  limit:
    description:
    - Maximum number of targets to return in one call. Ignored when I(name) is set.
    - Manual pagination only; see I(marker) and the returned I(resume_token).
    type: int
  marker:
    description:
    - Continuation token for the next page, from a previous call's I(resume_token). Ignored when
      I(name) is set.
    - Sent as the API's C(resume-token) query parameter.
    type: str

seealso:
- module: dellemc.objectscale.notification_target
  description: Create, update and delete webhook notification targets.

notes:
- Roles. Read operations require the I(SYSTEM_ADMIN), I(NAMESPACE_ADMIN) or I(SYSTEM_MONITOR) role.
- A 403 from the cluster fails with C(Insufficient permissions) and names all three roles.
- I(resume_token) is extracted from the API response's nested C(pagination.resume-token) field
  (verified against a live array — it is not a top-level field) and is absent once the last page
  has been returned.
- Supports ObjectScale 4.4 and 4.3. The C(/rest/v1/object-webhook-targets) API is unchanged between
  these two versions; no version-specific behavior exists in this module.
- I(auth_token_set)/I(ca_certificate_set) always report C(false) from this module. Verified against
  live ObjectScale 4.4 and 4.3 arrays — the API never returns any field or indicator for
  I(auth_token)/I(ca_certificate) on C(GET), even for a target where either was just configured
  with C(notification_target). There is no way for a query-only module to determine whether these
  are actually set; use C(notification_target) in the same task run that configures them if this
  needs to be known accurately.
'''

EXAMPLES = r'''
- name: Query a single webhook notification target by name
  dellemc.objectscale.notification_target_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
  register: single_target

- name: List every target in a namespace
  dellemc.objectscale.notification_target_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    namespace: production
  register: all_targets

- name: List the first page of targets, 20 at a time
  dellemc.objectscale.notification_target_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    namespace: production
    limit: 20
  register: first_page

- name: Fetch the next page using the previous resume_token
  dellemc.objectscale.notification_target_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    namespace: production
    limit: 20
    marker: "{{ first_page.resume_token }}"
  register: second_page
  when: first_page.resume_token is defined

- name: List only targets whose name starts with "pagerduty"
  dellemc.objectscale.notification_target_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    namespace: production
    prefix: pagerduty
  register: pagerduty_targets
'''

RETURN = r'''
changed:
    description: Always C(false) — this is a read-only module.
    type: bool
    returned: always
notification_targets:
    description: The matching webhook notification targets.
    type: list
    elements: dict
    returned: always
    contains:
        id:
            description: Server-generated URN identifier, C(urn:osc:webhook::<namespace>:<name>).
            type: str
        name:
            description: Webhook target name.
            type: str
        url:
            description: Webhook endpoint URL.
            type: str
        comment:
            description: Description/comment.
            type: str
        is_enabled:
            description: Whether the target is enabled.
            type: bool
        status:
            description: Server-computed status, for example C(ENABLED).
            type: str
        pre_backoff_retries:
            description: Pre-backoff retry count.
            type: int
        backoff_retries:
            description: Backoff retry count.
            type: int
        auth_token_set:
            description: Whether an auth_token is configured. The value itself is never returned.
            type: bool
        ca_certificate_set:
            description: Whether a ca_certificate is configured. The value itself is never returned.
            type: bool
resume_token:
    description: Continuation token for the next page. Absent on the last page, and when I(name) is set.
    type: str
    returned: when more results exist beyond the current page
'''

import socket  # noqa: E402
from time import monotonic  # noqa: E402

from ansible.module_utils.basic import AnsibleModule  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils.webhook_api import (  # noqa: E402
    WebhookApi,
    build_timing,
    describe_error,
    sanitize_target,
)


def get_query_parameters():
    """Argument spec for the info module's query options; all optional except namespace."""
    return {
        'name': {'type': 'str'},
        'namespace': {'type': 'str', 'required': True},
        'prefix': {'type': 'str'},
        'limit': {'type': 'int'},
        'marker': {'type': 'str'},
    }


def main():
    module_params = utils.get_objectscale_management_host_parameters()
    module_params.update(get_query_parameters())
    started = monotonic()
    module = AnsibleModule(argument_spec=module_params, supports_check_mode=True)
    params = module.params

    socket.setdefaulttimeout(params['timeout'])
    try:
        login_started = monotonic()
        client = utils.get_objectscale_connection(params)
        login_seconds = monotonic() - login_started
        api = WebhookApi(client, timeout=params['timeout'])

        if params.get('name'):
            target = api.get_webhook_target(params['name'], params['namespace'])
            targets = [sanitize_target(target)] if target is not None else []
            extra = {}
        else:
            result = api.list_webhook_targets(params['namespace'], limit=params.get('limit'),
                                               prefix=params.get('prefix'), marker=params.get('marker'))
            targets = [sanitize_target(item) for item in result['items']]
            extra = {'resume_token': result['resume_token']} if result.get('resume_token') else {}
    except Exception as e:
        module.fail_json(msg=describe_error(e, "Failed to query webhook notification targets", params, write=False))

    module.exit_json(changed=False, notification_targets=targets,
                     timing=build_timing(api, login_seconds, started), **extra)


if __name__ == '__main__':  # pragma: no cover
    main()
