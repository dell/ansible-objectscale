#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing ObjectScale webhook notification targets"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: notification_target

version_added: '1.1.0'

short_description: Manage webhook notification targets on Dell ObjectScale

description:
- Creates, updates and deletes webhook notification targets through the
  C(/rest/v1/object-webhook-targets) REST API.
- Updates are idempotent. I(url), I(comment), I(is_enabled), I(pre_backoff_retries) and
  I(backoff_retries) are compared with the current state; only the fields that differ are sent.
- I(auth_token) and I(ca_certificate) are never returned by the API, so they cannot be compared.
  Whenever either is specified the module sends it and reports C(changed=true).
- After a successful create or update the module reads the target back and returns the
  confirmed state.
- Deleting a target that does not exist reports C(changed=false) and does not fail.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
- dellemc.objectscale.objectscale

attributes:
  check_mode:
    description: Can run in C(check_mode) and return changed status prediction without modifying target.
    support: full
    details:
    - Check mode reads the current target (if any), works out whether a create, update or delete
      would be needed, and reports C(changed) without sending any write to the cluster.
  diff_mode:
    description: Will return details on what has changed (or possibly needs changing in C(check_mode)), when in diff mode.
    support: full
    details:
    - Diff output lists the fields that changed in C(diff.before) and C(diff.after).
      I(auth_token) and I(ca_certificate) show C((not comparable)) before and C((provided)) after,
      since their current value can never be read back from the cluster.

options:
  name:
    description:
    - Name of the webhook notification target.
    - Must be 1-63 characters, letters and digits only (verified against a live array — the API
      independently rejects hyphens and other special characters).
    - Not editable after creation.
    type: str
    required: true
  namespace:
    description:
    - ObjectScale namespace the target belongs to.
    - Sent as the C(x-emc-namespace) header on every request. Targets are isolated per namespace;
      the same I(name) can exist in two different namespaces as distinct targets.
    type: str
    required: true
  state:
    description:
    - Whether the target should exist (C(present)) or not (C(absent)).
    type: str
    required: true
    choices: [present, absent]
  url:
    description:
    - Webhook endpoint URL that notifications are sent to.
    - Required when creating a target. The API never attempts a connection to the endpoint, so the
      module emits a C(module.warn()) note rather than failing if it is unreachable. It does,
      however, require the hostname to be DNS-resolvable (verified against live ObjectScale 4.4
      and 4.3 arrays) — an unresolvable hostname fails the create/update with a server-side
      C(Endpoint URL is invalid) error, which the module surfaces as-is; it is not validated
      client-side.
    type: str
  auth_token:
    description:
    - JWT or opaque token sent in the C(Authorization) header of each notification.
    - Restricted; never returned by the API. Whenever provided the module sends it and reports
      C(changed=true), since the current value cannot be compared.
    type: str
  ca_certificate:
    description:
    - PEM-encoded X.509 certificate used to validate the webhook endpoint's server certificate.
    - Restricted; never returned by the API. Whenever provided the module sends it and reports
      C(changed=true), since the current value cannot be compared.
    type: str
  pre_backoff_retries:
    description:
    - Pre-backoff retry count of events while the webhook target is offline. Must be between 0 and 10.
    - Returned by the API as a string and compared like any other field (verified against a live
      array — it is not a blind field).
    type: int
  backoff_retries:
    description:
    - Backoff retry count of events while the webhook target is offline. Must be between 0 and 23.
    - Returned by the API as a string and compared like any other field (verified against a live
      array — it is not a blind field).
    type: int
  comment:
    description:
    - Description of the target. At most 1000 characters.
    - Restricted character set, verified against live ObjectScale 4.4 and 4.3 arrays — letters,
      digits, whitespace, and C(. @ ! ? = ") only. Any other character, including a hyphen, is
      rejected client-side before any API call.
    type: str
  is_enabled:
    description:
    - Whether the target is enabled. When C(false) the target does not send or back up notifications.
    type: bool

seealso:
- module: dellemc.objectscale.notification_target_info
  description: Query existing webhook notification targets.

notes:
- At least I(url) must be specified when creating a new target (I(state=present) and no target
  with I(name) exists yet in I(namespace)).
- Roles. Create, update and delete require the I(SYSTEM_ADMIN) or I(NAMESPACE_ADMIN) role.
- I(name) validation (1-63 alphanumeric characters) runs before any API call. A value outside this
  format, I(pre_backoff_retries)/I(backoff_retries) outside their ranges, I(comment) over 1000
  characters, or I(comment) containing a character outside its allowed set, fails the task with
  C(Validation error:) and no request is sent.
- A 403 from the cluster fails with C(Insufficient permissions) and names the SYSTEM_ADMIN or
  NAMESPACE_ADMIN role required for webhook target write operations.
- Supports ObjectScale 4.4 and 4.3. The C(/rest/v1/object-webhook-targets) API is unchanged between
  these two versions; no version-specific behavior exists in this module.
- I(auth_token_set)/I(ca_certificate_set) in the returned I(notification_target) reflect whether the
  field was supplied in *this* task run, not whether it is actually configured on the cluster.
  Verified against live ObjectScale 4.4 and 4.3 arrays — neither the create/update response nor a
  follow-up C(GET) ever indicates whether I(auth_token)/I(ca_certificate) are set, even immediately
  after setting them. A later run of this module, or a C(notification_target_info) lookup, that
  does not supply the field cannot determine the true server-side state and reports C(false)
  regardless of what is actually configured.
'''

EXAMPLES = r'''
- name: Create a webhook notification target with all properties
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
    state: present
    url: "https://events.pagerduty.com/webhook"
    auth_token: "{{ vault_webhook_auth_token }}"
    ca_certificate: "{{ vault_ca_cert }}"
    pre_backoff_retries: 3
    backoff_retries: 5
    comment: PagerDuty integration
    is_enabled: true

- name: Create a target with only the required parameters
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: slackbasic
    namespace: staging
    state: present
    url: "https://hooks.slack.com/myurl"

- name: Update the endpoint and comment of an existing target
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
    state: present
    url: "https://events.pagerduty.com/webhook/v2"
    comment: Updated PagerDuty integration

- name: Rotate the webhook auth token (always reports changed)
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
    state: present
    auth_token: "{{ vault_webhook_auth_token_new }}"

- name: Delete a webhook notification target
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
    state: absent

- name: Preview a change without applying it (run with --check --diff)
  dellemc.objectscale.notification_target:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: pagerdutyalerts
    namespace: production
    state: present
    url: "https://events.pagerduty.com/webhook/v3"
  check_mode: true
  diff: true
  register: dry_run
'''

RETURN = r'''
changed:
    description: Whether the webhook notification target was created, updated or deleted.
    type: bool
    returned: always
notification_target:
    description:
    - The webhook notification target state after the operation. Absent when I(state=absent) and
      the target did not exist.
    type: dict
    returned: when state=present, or state=absent and a target was deleted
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
            description: Server-computed status (read-only), for example C(ENABLED).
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
diff:
    description: Before/after state, present when diff mode is enabled and C(changed=true).
    type: dict
    returned: when diff mode enabled and changed
audit:
    description: Structured audit record of the create, update or delete attempt.
    type: dict
    returned: when a create, update or delete was attempted
    contains:
        operation:
            description: C(create), C(update) or C(delete).
            type: str
        target_name:
            description: The I(name) parameter.
            type: str
        namespace:
            description: The I(namespace) parameter.
            type: str
        outcome:
            description: C(success) or C(failure).
            type: str
'''

import re  # noqa: E402
import socket  # noqa: E402
from time import monotonic  # noqa: E402

from ansible.module_utils.basic import AnsibleModule  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (  # noqa: E402
    ApiException,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.webhook_api import (  # noqa: E402
    BLIND_FIELDS,
    WebhookApi,
    build_timing,
    derive_urn,
    describe_error,
    sanitize_target,
)

NAME_PATTERN = re.compile(r'^[A-Za-z0-9]{1,63}$')
COMMENT_MAX_LENGTH = 1000
# Verified against live ObjectScale 4.4/4.3 arrays: the server rejects any other character
# (including a plain hyphen) with "Comment must be whitespace, A-Z, a-z, 0-9 . @ ! ? = \"".
COMMENT_PATTERN = re.compile(r'^[\sA-Za-z0-9.@!?="]*$')
PRE_BACKOFF_RETRIES_RANGE = (0, 10)
BACKOFF_RETRIES_RANGE = (0, 23)

# Comparable fields: returned by GET and compared like any other field (R4 correction).
COMPARABLE_FIELDS = ('url', 'comment', 'is_enabled', 'pre_backoff_retries', 'backoff_retries')

INSUFFICIENT_PERMISSIONS_MESSAGE = ("Insufficient permissions: SYSTEM_ADMIN or NAMESPACE_ADMIN role "
                                    "required for webhook target write operations.")


def get_target_parameters():
    """Argument spec for the webhook target identity, state and configurable properties."""
    return {
        'name': {'type': 'str', 'required': True},
        'namespace': {'type': 'str', 'required': True},
        'state': {'type': 'str', 'required': True, 'choices': ['present', 'absent']},
        'url': {'type': 'str'},
        'auth_token': {'type': 'str', 'no_log': True},
        'ca_certificate': {'type': 'str', 'no_log': True},
        'pre_backoff_retries': {'type': 'int'},
        'backoff_retries': {'type': 'int'},
        'comment': {'type': 'str'},
        'is_enabled': {'type': 'bool'},
    }


def validate_name(name):
    """Returns a validation error message for an out-of-format name, or None."""
    if not NAME_PATTERN.match(name):
        return "Validation error: name must be 1-63 alphanumeric characters (got {0!r})".format(name)
    return None


def validate_ranges(params):
    """Returns the first range violation message among the module's int parameters, or None."""
    for field, (low, high) in (('pre_backoff_retries', PRE_BACKOFF_RETRIES_RANGE),
                               ('backoff_retries', BACKOFF_RETRIES_RANGE)):
        value = params.get(field)
        if value is None:
            continue
        if value < low or value > high:
            return "Validation error: {0} must be between {1} and {2} (got {3})".format(field, low, high, value)
    return None


def validate_comment(comment):
    """Returns a validation error message for an over-length or disallowed-character comment, or None."""
    if comment is None:
        return None
    if len(comment) > COMMENT_MAX_LENGTH:
        return "Validation error: comment must be <= {0} characters (got {1})".format(COMMENT_MAX_LENGTH, len(comment))
    if not COMMENT_PATTERN.match(comment):
        return ("Validation error: comment may only contain letters, digits, whitespace, and "
                '. @ ! ? = " (got {0!r})'.format(comment))
    return None


def to_api_value(value):
    """Converts a native value to the string form the webhook target API expects."""
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return str(value)


def changed_comparable_fields(params, current):
    """Fields among COMPARABLE_FIELDS that were specified and differ from the current target.

    ``current`` is the raw API dict (string-typed); ``params`` are the module's native-typed
    values. Comparison casts the current value to the same type as the desired one.
    """
    changes = {}
    for field in COMPARABLE_FIELDS:
        desired = params.get(field)
        if desired is None:
            continue
        current_raw = current.get(field)
        if field == 'is_enabled':
            current_value = str(current_raw).strip().lower() == 'true' if current_raw is not None else None
        elif field in ('pre_backoff_retries', 'backoff_retries'):
            current_value = int(current_raw) if current_raw is not None else None
        else:
            current_value = current_raw
        if current_value != desired:
            changes[field] = desired
    return changes


def provided_blind_fields(params):
    """Blind fields that were specified in this run; always included in a PATCH payload."""
    return {field: params[field] for field in BLIND_FIELDS if params.get(field) is not None}


def build_create_payload(params):
    """The POST body: every specified parameter, API-string-ified."""
    fields = ('name', 'url') + COMPARABLE_FIELDS[1:] + BLIND_FIELDS
    return {field: to_api_value(params[field]) for field in fields if params.get(field) is not None}


def build_diff(current, comparable_changes, blind_changes):
    """``diff.before``/``diff.after`` dicts covering the fields that are about to change.

    Comparable fields show their actual native-typed before/after value (cast from the API's
    string form for ``before``). Blind fields show the fixed ``(not comparable)`` / ``(provided)``
    notation, since their current server-side value can never be read back.
    """
    diff_before, diff_after = {}, {}
    for field, desired in comparable_changes.items():
        current_raw = current.get(field)
        if field == 'is_enabled':
            diff_before[field] = str(current_raw).strip().lower() == 'true' if current_raw is not None else None
        elif field in ('pre_backoff_retries', 'backoff_retries'):
            diff_before[field] = int(current_raw) if current_raw is not None else None
        else:
            diff_before[field] = current_raw
        diff_after[field] = desired
    for field in blind_changes:
        diff_before[field] = '(not comparable)'
        diff_after[field] = '(provided)'
    return {'before': diff_before, 'after': diff_after}


def apply_blind_field_knowledge(sanitized, params):
    """Overrides auth_token_set/ca_certificate_set using what THIS run actually sent.

    Verified against a live array (ObjectScale 4.4, 2026-11-11): neither the POST/PATCH
    response nor a subsequent GET ever includes any field, flag or indicator for auth_token or
    ca_certificate, even immediately after creating a target with one set. ``sanitize_target()``
    therefore always computes C(False) for both from the raw API dict. The only moment the module
    can ever know a blind field is actually configured is the single task run that supplies it;
    this is applied here so a create/update that just set it reports C(true) instead of the
    always-C(false) the bare API readback would otherwise give. A target queried without
    supplying the field (including every notification_target_info lookup) cannot determine the
    true server-side state and will report C(false) regardless of what is actually configured.
    """
    if params.get('auth_token') is not None:
        sanitized['auth_token_set'] = True
    if params.get('ca_certificate') is not None:
        sanitized['ca_certificate_set'] = True
    return sanitized


def build_audit_record(operation, target_name, namespace, outcome):
    return {'operation': operation, 'target_name': target_name, 'namespace': namespace, 'outcome': outcome}


def rbac_message():
    return INSUFFICIENT_PERMISSIONS_MESSAGE


def main():
    module_params = utils.get_objectscale_management_host_parameters()
    module_params.update(get_target_parameters())
    started = monotonic()
    module = AnsibleModule(argument_spec=module_params, supports_check_mode=True)
    params = module.params

    error = (validate_name(params['name']) or validate_ranges(params)
             or validate_comment(params.get('comment')))
    if error:
        module.fail_json(msg=error)

    socket.setdefaulttimeout(params['timeout'])
    try:
        login_started = monotonic()
        client = utils.get_objectscale_connection(params)
        login_seconds = monotonic() - login_started
        api = WebhookApi(client, timeout=params['timeout'])
        current = api.get_webhook_target(params['name'], params['namespace'])
    except Exception as e:
        module.fail_json(msg=describe_error(e, "Failed to read the current webhook target", params, write=False))

    timing_kwargs = {'login_seconds': login_seconds, 'started': started}

    if params['state'] == 'absent':
        handle_absent(module, api, params, current, timing_kwargs)
        return

    if current is None:
        handle_create(module, api, params, timing_kwargs)
    else:
        handle_update(module, api, params, current, timing_kwargs)


def handle_absent(module, api, params, current, timing_kwargs):
    if current is None:
        module.exit_json(changed=False, timing=build_timing(api, **timing_kwargs))
    urn = current.get('id') or derive_urn(params['namespace'], params['name'])
    if module.check_mode:
        module.exit_json(changed=True, notification_target=sanitize_target(current),
                         timing=build_timing(api, **timing_kwargs))
    try:
        api.delete_webhook_target(urn, params['namespace'])
    except Exception as e:
        audit = build_audit_record('delete', params['name'], params['namespace'], 'failure')
        if isinstance(e, ApiException) and getattr(e, 'status', None) == 403:
            module.fail_json(msg=rbac_message(), audit=audit)
        module.fail_json(msg=describe_error(e, "Failed to delete the webhook target", params), audit=audit)
    audit = build_audit_record('delete', params['name'], params['namespace'], 'success')
    module.exit_json(changed=True, audit=audit, timing=build_timing(api, **timing_kwargs))


def handle_create(module, api, params, timing_kwargs):
    if not params.get('url'):
        module.fail_json(msg="Validation error: url is required to create a new webhook target")
    payload = build_create_payload(params)
    if module.check_mode:
        module.exit_json(changed=True, notification_target=sanitize_target(payload), timing=build_timing(api, **timing_kwargs))
    try:
        api.create_webhook_target(payload, params['namespace'])
        confirmed = api.get_webhook_target(params['name'], params['namespace'])
    except Exception as e:
        audit = build_audit_record('create', params['name'], params['namespace'], 'failure')
        if isinstance(e, ApiException) and getattr(e, 'status', None) == 403:
            module.fail_json(msg=rbac_message(), audit=audit)
        module.fail_json(msg=describe_error(e, "Failed to create the webhook target", params), audit=audit)
    # ObjectScale does not validate that the webhook endpoint is reachable, so the module cannot
    # either; this is a static best-practice note on every create, not a live reachability probe.
    module.warn("ObjectScale does not validate that the webhook endpoint URL is reachable. "
                "Verify delivery from the target application once notifications begin.")
    audit = build_audit_record('create', params['name'], params['namespace'], 'success')
    sanitized = apply_blind_field_knowledge(sanitize_target(confirmed), params)
    module.exit_json(changed=True, notification_target=sanitized, audit=audit,
                     timing=build_timing(api, **timing_kwargs))


def handle_update(module, api, params, current, timing_kwargs):
    comparable_changes = changed_comparable_fields(params, current)
    blind_changes = provided_blind_fields(params)
    if not comparable_changes and not blind_changes:
        module.exit_json(changed=False, notification_target=sanitize_target(current),
                         timing=build_timing(api, **timing_kwargs))

    # The PATCH payload: changed comparable fields (API-string-ified) plus any provided blind
    # fields (always sent as-is, since their current value can never be read back for comparison).
    payload = {field: to_api_value(value) for field, value in comparable_changes.items()}
    payload.update(blind_changes)

    diff = build_diff(current, comparable_changes, blind_changes)
    extra = {'diff': diff} if module._diff else {}
    if module.check_mode:
        predicted = sanitize_target({**current, **payload})
        module.exit_json(changed=True, notification_target=predicted, timing=build_timing(api, **timing_kwargs), **extra)

    urn = current.get('id') or derive_urn(params['namespace'], params['name'])
    try:
        api.update_webhook_target(urn, payload, params['namespace'])
        confirmed = api.get_webhook_target(params['name'], params['namespace'])
    except Exception as e:
        audit = build_audit_record('update', params['name'], params['namespace'], 'failure')
        if isinstance(e, ApiException) and getattr(e, 'status', None) == 403:
            module.fail_json(msg=rbac_message(), audit=audit)
        module.fail_json(msg=describe_error(e, "Failed to update the webhook target", params), audit=audit)
    audit = build_audit_record('update', params['name'], params['namespace'], 'success')
    sanitized = apply_blind_field_knowledge(sanitize_target(confirmed), params)
    module.exit_json(changed=True, notification_target=sanitized, audit=audit,
                     timing=build_timing(api, **timing_kwargs), **extra)


if __name__ == '__main__':  # pragma: no cover
    main()
