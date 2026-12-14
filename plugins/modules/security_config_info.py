#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for querying ObjectScale security settings"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: security_config_info

version_added: '1.1.0'

short_description: Get security settings from Dell ObjectScale

description:
- Reads the ObjectScale security settings through the C(/config-admin/security) REST API.
- Returns all 18 settings grouped by category, with native types (booleans, integers and strings).
- The module only reads; it never changes the cluster and always reports C(changed=false).

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
- dellemc.objectscale.objectscale

attributes:
  check_mode:
    description: Can run in C(check_mode) and return changed status prediction without modifying target.
    support: full
  diff_mode:
    description: This module does not return diff information (read-only info module).
    support: none

seealso:
- module: dellemc.objectscale.security_config
  description: Change the same security settings.

notes:
- Roles. This module only reads. The API reference lists reading as unrestricted, but in testing on
  ObjectScale 4.3 and 4.4 a System Monitor, and a user with only the Namespace Administrator role, were rejected
  with HTTP 500 and the message C(Insufficient permissions). Use a System Administrator or Security Administrator account. Changing the
  settings with M(dellemc.objectscale.security_config) needs the System Administrator or Security Administrator
  role for password rules and account lockout, and the System Administrator role for session settings and the
  user agreement, according to the ObjectScale 4.4 Administration Guide (Tables 95-97); the API did not apply
  that split in testing. Portal UI check on 4.4 with all three users showed the portal UI also does not enforce
  the split; all users could change settings with no blocking or error messages.
- C(session_max_life_time_minutes) and C(password_max_total_char_count) are available through the API
  only; neither is shown in the ObjectScale Portal or listed in the Admin Guide.
- I(timeout) limits the login and each request, in seconds (default 30, minimum 1). The login is retried up to three
  times, so an unreachable cluster can take about four times I(timeout) before the task reports C(Failed to connect).
- ObjectScale can take a second or two to report a change, so a query that runs right after an update may
  still show the earlier values.
- Troubleshooting. If the cluster cannot be reached the task fails with
  C(Failed to connect to ObjectScale at host:port) and the reason; check the host, the port (default 4443),
  the firewall and I(validate_certs). Wrong or expired credentials fail with C(Authentication failed for user),
  and an untrusted certificate with a message about trusting the cluster's CA certificate. A role the cluster
  rejects with C(Insufficient permissions) fails with that reason and a reminder that the System Administrator
  or Security Administrator role is required. If the cluster rejects the request the task fails with
  C(Failed to read the security settings) followed by the message returned by the cluster.
'''

EXAMPLES = r'''
- name: Get the security settings
  dellemc.objectscale.security_config_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
  register: result

- name: Show the session idle timeout
  ansible.builtin.debug:
    msg: "{{ result.security_config.session_management.session_max_idle_time_minutes }}"
'''

RETURN = r'''
changed:
    description: Always C(false); the module does not change anything.
    type: bool
    returned: always
security_config:
    description: The security settings, normalized to native types and grouped by category.
    type: dict
    returned: on success
    contains:
        password_policy:
            description:
            - Password rule settings.
            - Keys are C(password_rules_enabled), C(password_min_total_char_count), C(password_max_total_char_count),
              C(password_min_uppercase_char_count), C(password_min_lowercase_char_count),
              C(password_min_numeric_char_count), C(password_min_special_char_count), C(password_min_char_change),
              C(password_expiry_days), C(password_min_life_time_hours) and C(password_history_count).
            type: dict
        account_lockout:
            description:
            - Account lockout settings.
            - Keys are C(user_max_login_attempts) and C(user_inactive_lock_days).
            type: dict
        session_management:
            description:
            - Session settings.
            - Keys are C(session_max_active_count_per_user), C(session_max_life_time_minutes),
              C(session_max_idle_time_minutes) and C(session_max_ui_idle_time_minutes).
            type: dict
        user_agreement:
            description:
            - User agreement banner.
            - The only key is C(user_agreement_text).
            type: dict
timing:
    description:
    - Durations in seconds of the steps of this task, rounded to 2 decimals. It holds no settings values or credentials.
    - C(login_seconds) is the time to log in and set up the client. C(get_seconds) is the first read of the settings.
    - C(module_seconds) is the time from the start of the module to the end of its work. It does not include the start-up
      of the Python process or the logout that runs when the process exits.
    type: dict
    returned: on success
    contains:
        login_seconds:
            description: Time to log in and set up the client.
            type: float
        get_seconds:
            description: Duration of the first read of the settings.
            type: float
        module_seconds:
            description: Time spent in the module, from its start to the end of its work.
            type: float
'''

import socket  # noqa: E402
from time import monotonic  # noqa: E402

from ansible.module_utils.basic import AnsibleModule  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import (  # noqa: E402
    SecurityConfigApi,
    build_timing,
    describe_error,
    group_by_category,
    normalize_config,
)


def main():
    started = monotonic()
    module = AnsibleModule(argument_spec=utils.get_objectscale_management_host_parameters(), supports_check_mode=True)
    timeout = module.params['timeout']
    if timeout < 1:
        module.fail_json(msg=f"Validation error: timeout must be >= 1 (got {timeout})")
    # The shared login helper has no timeout of its own, so it is limited through the socket default.
    socket.setdefaulttimeout(timeout)
    try:
        login_started = monotonic()
        client = utils.get_objectscale_connection(module.params)
        login_seconds = monotonic() - login_started
        api = SecurityConfigApi(client, timeout=timeout)
        current = normalize_config(api.get_security_config())
    except Exception as e:
        module.fail_json(msg=describe_error(e, "Failed to read the security settings", module.params))
    module.exit_json(changed=False, security_config=group_by_category(current),
                     timing=build_timing(api, login_seconds, started))


if __name__ == '__main__':  # pragma: no cover
    main()
