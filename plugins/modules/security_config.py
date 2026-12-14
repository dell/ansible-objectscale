#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for configuring ObjectScale security settings"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: security_config

version_added: '1.1.0'

short_description: Configure security settings on Dell ObjectScale

description:
- Updates the ObjectScale security settings through the C(/config-admin/security) REST API.
- Covers password rules, account lockout, session management and the user agreement banner.
- Only the settings that are specified are compared with the current state, and only those that
  differ are sent; all other settings are left unchanged.
- The module is idempotent. When every specified value already matches, nothing is sent and
  C(changed) is C(false).
- After a successful update the module reads the settings back and returns the confirmed state.
- Every value is validated client-side before any change is made. Valid ranges follow the
  ObjectScale 4.4 Administration Guide (Tables 95-97, pp. 276-278).
- The API is atomic; if the update is rejected, all settings keep their previous values.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
- dellemc.objectscale.objectscale

attributes:
  check_mode:
    description: Can run in C(check_mode) and return changed status prediction without modifying target.
    support: full
    details:
    - Check mode reads the current settings, works out which values differ and reports C(changed)
      without sending any update. Every field is compared exactly; there are no secret fields.
  diff_mode:
    description: Will return details on what has changed (or possibly needs changing in C(check_mode)), when in diff mode.
    support: full
    details:
    - Diff output lists only the changed fields, grouped by category (C(password_policy),
      C(account_lockout), C(session_management), C(user_agreement)), in C(diff.before) and
      C(diff.after). Nothing needs to be hidden.

options:
  password_rules_enabled:
    description:
    - Enable or disable enforcement of the password rules.
    - Admin Guide 4.4, Table 95
    - API field C(passwordRulesEnabled).
    type: bool
  password_min_total_char_count:
    description:
    - Minimum number of characters in a password. Must be between 8 and 256.
    - Must not exceed I(password_max_total_char_count).
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinTotalCharCount).
    type: int
  password_max_total_char_count:
    description:
    - Maximum number of characters in a password.
    - Must not be less than I(password_min_total_char_count).
    - Available through the API only; not in the Admin Guide or the ObjectScale Portal.
    - API field C(passwordMaxTotalCharCount).
    type: int
  password_min_uppercase_char_count:
    description:
    - Minimum number of uppercase characters in a password. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinUppercaseCharCount).
    type: int
  password_min_lowercase_char_count:
    description:
    - Minimum number of lowercase characters in a password. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinLowercaseCharCount).
    type: int
  password_min_numeric_char_count:
    description:
    - Minimum number of numeric characters in a password. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinNumericCharCount).
    type: int
  password_min_special_char_count:
    description:
    - Minimum number of special characters in a password. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinSpecialCharCount).
    type: int
  password_min_char_change:
    description:
    - Minimum number of characters that must change from the previous password. Must be at least 3.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinCharChange).
    type: int
  password_expiry_days:
    description:
    - Number of days after which a password expires. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordExpiryDays).
    type: int
  password_min_life_time_hours:
    description:
    - Minimum number of hours before a password can be changed again. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordMinLifeTimeHours).
    type: int
  password_history_count:
    description:
    - Number of previous passwords that cannot be reused. Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(passwordHistoryCount).
    type: int
  user_max_login_attempts:
    description:
    - Number of failed login attempts before an account is locked. Must be at least 3.
    - Admin Guide 4.4, Table 95
    - API field C(userMaxLoginAttempts).
    type: int
  user_inactive_lock_days:
    description:
    - Number of days after which a user whose password has not been changed is locked (called Max lock day in
      the Admin Guide). Must be at least 1.
    - Admin Guide 4.4, Table 95
    - API field C(userInactiveLockDays).
    type: int
  session_max_active_count_per_user:
    description:
    - Maximum number of concurrent sessions per user. Must be at least 2.
    - Admin Guide 4.4, Table 96
    - API field C(sessionMaxActiveCountPerUser).
    type: int
  session_max_life_time_minutes:
    description:
    - Maximum lifetime of a session in minutes.
    - Available through the API only; not in the Admin Guide or the ObjectScale Portal.
    - API field C(sessionMaxLifeTimeMinutes).
    type: int
  session_max_idle_time_minutes:
    description:
    - Maximum idle time of a session in minutes. Must be at least 15.
    - Admin Guide 4.4, Table 96
    - API field C(sessionMaxIdleTimeMinutes).
    type: int
  session_max_ui_idle_time_minutes:
    description:
    - Maximum idle time of a Portal UI session in minutes. Must be at least 10.
    - Must not exceed I(session_max_idle_time_minutes).
    - Admin Guide 4.4, Table 96
    - API field C(sessionMaxUIIdleTimeMinutes).
    type: int
  user_agreement_text:
    description:
    - Text of the user agreement banner shown at login. At most 5000 characters.
    - An empty string clears the banner.
    - Admin Guide 4.4, Table 97
    - API field C(userAgreementText).
    type: str

seealso:
- module: dellemc.objectscale.security_config_info
  description: Read the same security settings.

notes:
- At least one setting must be specified.
- Roles. The ObjectScale 4.4 Administration Guide says password rule and account lockout settings
  (Table 95) require the System Administrator or Security Administrator role, and session settings
  (Table 96) and the user agreement (Table 97) require the System Administrator role. The module does
  not check roles itself.
- In testing on ObjectScale 4.3 and 4.4 the REST API did not apply this split. A user with only the Security
  Administrator role, and a user with only the System Administrator role, could each read and change every
  category. A System Monitor, and a user with only the Namespace Administrator role, are rejected for both
  reading and changing, with HTTP 500 and the message C(Insufficient permissions) instead of a 403. The API reference
  lists these calls as having no restrictions.
  Portal UI check on 4.4 with all three users showed the portal UI also does not enforce the split; all users
  could change settings with no blocking or error messages. If your cluster returns 403 for the split, the module
  reports which role the changed settings need.
- I(password_max_total_char_count) and I(session_max_life_time_minutes) are API-only; neither is shown in the
  ObjectScale Portal or listed in the Admin Guide.
- Concurrent changes by other administrators are last-write-wins; the API offers no locking.
- I(timeout) limits the login and each request, in seconds (default 30, minimum 1). The login is retried up to three
  times, so an unreachable cluster can take about four times I(timeout) before the task reports C(Failed to connect).
- ObjectScale can take a second or two to report an update. After sending one, the module waits up to 10 seconds
  for the new values to appear before returning them. A task that runs right after another change may still read
  the earlier values.
- On ObjectScale 4.3, turning on password rules while the administrator's own password did not meet them flagged
  that account as needing a password reset until the rules were turned off again. Configuration calls kept
  working. Use a password that meets the rules before enabling them.
- Cross-field rules are checked against the current settings merged with the supplied values.
  I(password_min_total_char_count) must not exceed I(password_max_total_char_count), and
  I(session_max_ui_idle_time_minutes) must not exceed I(session_max_idle_time_minutes).
- >-
  Troubleshooting. A value outside its range fails before anything is sent, for example
  C(Validation error: password_min_total_char_count must be >= 8 (got 5)). A cross-field violation fails
  with C(Validation error: password_min_total_char_count (40) must not exceed password_max_total_char_count (30)).
  A 403 fails with a message naming the role needed for the settings being changed. A role the cluster rejects
  with C(Insufficient permissions) fails with that reason and a reminder that the System Administrator or Security
  Administrator role is required. Wrong or expired credentials fail with C(Authentication failed for user), and an
  untrusted certificate with a message about trusting the cluster's CA certificate. If the cluster cannot be
  reached the task fails with C(Failed to connect to ObjectScale at host:port) and the reason; check the host,
  the port (default 4443), the firewall and I(validate_certs).
- In check mode the module still reads the current settings from the cluster, so it fails if the cluster is unreachable.
'''

EXAMPLES = r'''
- name: Enforce a password complexity policy
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    password_rules_enabled: true
    password_min_total_char_count: 12
    password_max_total_char_count: 64
    password_min_uppercase_char_count: 2
    password_min_lowercase_char_count: 2
    password_min_numeric_char_count: 2
    password_min_special_char_count: 1
    password_min_char_change: 4
    password_expiry_days: 90
    password_min_life_time_hours: 24
    password_history_count: 10


- name: Harden session timeouts
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    session_max_idle_time_minutes: 30
    session_max_ui_idle_time_minutes: 20
    session_max_active_count_per_user: 20
    session_max_life_time_minutes: 480


- name: Configure account lockout
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    user_max_login_attempts: 5
    user_inactive_lock_days: 60


- name: Set the login banner
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    user_agreement_text: "Authorized use only. Activity may be monitored."


- name: Apply a combined compliance baseline
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    password_rules_enabled: true
    password_min_total_char_count: 14
    password_expiry_days: 60
    user_max_login_attempts: 4
    session_max_idle_time_minutes: 20
    session_max_ui_idle_time_minutes: 15
    user_agreement_text: "Compliance baseline applied."


- name: Preview a change without applying it (run with --check --diff)
  dellemc.objectscale.security_config:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    password_history_count: 12
  check_mode: true
  diff: true
  register: dry_run
'''

RETURN = r'''
changed:
    description: Whether the security settings were updated.
    type: bool
    returned: always
security_config:
    description:
    - The security settings, normalized to native types and grouped by category.
    - After an update this is the state read back from the cluster. When nothing needed to change it is
      the current state. In check mode it is the state that would result from the update.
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
    - C(put_seconds) is the update call. It is present only when an update was sent.
    - C(readback_get_seconds) is the last read after an update, which confirms the new values. It is present only when
      an update was sent.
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
        put_seconds:
            description: Duration of the update call.
            type: float
            returned: when an update was sent
        readback_get_seconds:
            description: Duration of the last read after an update.
            type: float
            returned: when an update was sent
        module_seconds:
            description: Time spent in the module, from its start to the end of its work.
            type: float
'''

import socket  # noqa: E402
from time import monotonic, sleep  # noqa: E402

from ansible.module_utils.basic import AnsibleModule  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (  # noqa: E402
    ApiException,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import (  # noqa: E402
    CATEGORY_MAP,
    FIELD_MAP,
    FIELD_TYPES,
    SecurityConfigApi,
    build_timing,
    describe_error,
    group_by_category,
    normalize_config,
    to_api_name,
    to_api_value,
)

USER_AGREEMENT_MAX_LENGTH = 5000

# ObjectScale can take a moment (about a second, sometimes more) to report an update, so the
# read-back after an update waits for the new values to appear.
CONFIRM_TIMEOUT_SECONDS = 10
CONFIRM_INTERVAL_SECONDS = 0.5

# field: (minimum, maximum); None means unbounded. Source: Admin Guide 4.4, Tables 95-97.
RANGE_LIMITS = {
    'password_min_total_char_count': (8, 256),
    'password_min_uppercase_char_count': (1, None),
    'password_min_lowercase_char_count': (1, None),
    'password_min_numeric_char_count': (1, None),
    'password_min_special_char_count': (1, None),
    'password_min_char_change': (3, None),
    'password_expiry_days': (1, None),
    'password_min_life_time_hours': (1, None),
    'password_history_count': (1, None),
    'user_max_login_attempts': (3, None),
    'user_inactive_lock_days': (1, None),
    'session_max_active_count_per_user': (2, None),
    'session_max_idle_time_minutes': (15, None),
    'session_max_ui_idle_time_minutes': (10, None),
}

# (field that must not exceed, field it is compared with)
CROSS_FIELD_RULES = (
    ('password_min_total_char_count', 'password_max_total_char_count'),
    ('session_max_ui_idle_time_minutes', 'session_max_idle_time_minutes'),
)
CROSS_FIELD_FIELDS = {name for rule in CROSS_FIELD_RULES for name in rule}

NO_SETTINGS_MESSAGE = ("At least one security setting parameter must be specified. "
                       "Use security_config_info to query current settings.")


def get_setting_parameters():
    """Argument spec for the 18 security settings; all optional, no ``state``."""
    return {name: {'type': FIELD_TYPES[name].__name__, 'required': False, 'no_log': False} for name in FIELD_MAP}


def validate_ranges(settings):
    """Returns the first range violation message, or None."""
    for field, (low, high) in RANGE_LIMITS.items():
        value = settings.get(field)
        if value is None:
            continue
        if value < low:
            return f"Validation error: {field} must be >= {low} (got {value})"
        if high is not None and value > high:
            return f"Validation error: {field} must be <= {high} (got {value})"
    text = settings.get('user_agreement_text')
    if text is not None and len(text) > USER_AGREEMENT_MAX_LENGTH:
        return (f"Validation error: user_agreement_text must be <= "
                f"{USER_AGREEMENT_MAX_LENGTH} characters (got {len(text)})")
    return None


def validate_timeout(timeout):
    """Returns an error message if the timeout is below 1 second, else None.

    A timeout of 0 would make every socket non-blocking and fail at once, and a negative one is invalid.
    """
    if timeout < 1:
        return f"Validation error: timeout must be >= 1 (got {timeout})"
    return None


def validate_cross_field(settings, current):
    """Checks cross-field rules on the current state merged with the settings being changed.

    A rule is only checked when at least one of its two fields is being changed, so an
    unrelated update is never blocked by a pre-existing inconsistency.
    """
    merged = {**current, **settings}
    for field, limit_field in CROSS_FIELD_RULES:
        if field not in settings and limit_field not in settings:
            continue
        value, limit = merged.get(field), merged.get(limit_field)
        if value is not None and limit is not None and value > limit:
            return f"Validation error: {field} ({value}) must not exceed {limit_field} ({limit})"
    return None


def group_changed(settings):
    """Groups settings by category, leaving out categories with no fields."""
    return {category: fields for category, fields in group_by_category(settings).items() if fields}


def read_confirmed(api, changes):
    """Reads the settings back, waiting until the cluster reports the values that were just written.

    Returns ``(settings, in_sync)``; ``in_sync`` is False if the timeout passed first.
    """
    deadline = monotonic() + CONFIRM_TIMEOUT_SECONDS
    while True:
        confirmed = normalize_config(api.get_security_config())
        if all(confirmed.get(k) == v for k, v in changes.items()):
            return confirmed, True
        if monotonic() >= deadline:
            return confirmed, False
        sleep(CONFIRM_INTERVAL_SECONDS)


def rbac_message(changed_fields):
    """Category-aware message for a 403, based on the settings that were being changed."""
    categories = {CATEGORY_MAP[f] for f in changed_fields}
    admin_only = [label for category, label in (('session_management', 'session settings'),
                                                ('user_agreement', 'the user agreement')) if category in categories]
    password_like = [label for category, label in (('password_policy', 'password policy'),
                                                   ('account_lockout', 'account lockout')) if category in categories]
    if admin_only:
        message = f"Updating {' and '.join(admin_only)} requires System Administrator role"
        if password_like:
            message += ". Security Administrator can only modify password policy settings."
        return message
    return (f"Updating {' and '.join(password_like)} settings requires "
            "System Administrator or Security Administrator role")


def main():
    module_params = utils.get_objectscale_management_host_parameters()
    module_params.update(get_setting_parameters())
    started = monotonic()
    module = AnsibleModule(argument_spec=module_params, supports_check_mode=True)

    settings = {k: module.params[k] for k in FIELD_MAP if module.params.get(k) is not None}
    if not settings:
        module.fail_json(msg=NO_SETTINGS_MESSAGE)
    error = validate_ranges(settings) or validate_timeout(module.params['timeout'])
    if error:
        module.fail_json(msg=error)

    # The shared login helper has no timeout of its own, so it is limited through the socket default.
    # Each Ansible task runs in its own short-lived process, so this does not leak into other tasks.
    socket.setdefaulttimeout(module.params['timeout'])
    try:
        login_started = monotonic()
        client = utils.get_objectscale_connection(module.params)
        login_seconds = monotonic() - login_started
        api = SecurityConfigApi(client, timeout=module.params['timeout'])
        current = normalize_config(api.get_security_config())
    except Exception as e:
        module.fail_json(msg=describe_error(e, "Failed to read the current security settings", module.params))

    changes = {k: v for k, v in settings.items() if current.get(k) != v}
    error = validate_cross_field(changes, current)
    if error:
        module.fail_json(msg=error)
    if not changes:
        module.exit_json(changed=False, security_config=group_by_category(current),
                         timing=build_timing(api, login_seconds, started))
    diff = {'before': group_changed({k: current.get(k) for k in changes}), 'after': group_changed(changes)}
    extra = {'diff': diff} if module._diff else {}
    if module.check_mode:
        module.exit_json(changed=True, security_config=group_by_category({**current, **changes}),
                         timing=build_timing(api, login_seconds, started), **extra)

    try:
        api.update_security_config({to_api_name(k): to_api_value(v) for k, v in changes.items()})
    except Exception as e:
        if isinstance(e, ApiException) and getattr(e, 'status', None) == 403:
            module.fail_json(msg=rbac_message(changes))
        module.fail_json(msg=describe_error(e, "Failed to update the security settings", module.params))

    try:
        confirmed, in_sync = read_confirmed(api, changes)
    except Exception as e:
        module.fail_json(changed=True, msg="The security settings were updated, but the confirmed state could not be read: "
                         + describe_error(e, "Failed to read the confirmed security settings", module.params))
    if not in_sync:
        lagging = ', '.join(k for k, v in changes.items() if confirmed.get(k) != v)
        module.warn(f"The update was accepted, but after {CONFIRM_TIMEOUT_SECONDS} seconds the cluster still reports the "
                    f"old value for: {lagging}. The returned security_config may not show the new values yet.")
    module.exit_json(changed=True, security_config=group_by_category(confirmed),
                     timing=build_timing(api, login_seconds, started), **extra)


if __name__ == '__main__':  # pragma: no cover
    main()
