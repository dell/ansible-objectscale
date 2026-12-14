#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing LDAP/AD authentication providers on Dell ObjectScale."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: authn_provider

version_added: '1.1.0'

short_description: Manages LDAP/AD authentication providers on Dell ObjectScale

description:
- Creates, updates and deletes LDAP and Active Directory authentication providers on
  the Dell ObjectScale storage system via the C(/vdc/admin/authnproviders) REST API.
- Authentication providers are VDC-scoped.
- C(Create), C(Update), and C(Delete) operations require the I(SECURITY_ADMIN) role. Reading
  providers requires I(SECURITY_ADMIN), I(SYSTEM_ADMIN) or I(SYSTEM_MONITOR).
- Use a least-privilege service account as the bind (manager) user.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
  - dellemc.objectscale.objectscale

attributes:
  check_mode:
    support: partial
    description: Can run in check mode and return changed status prediction without modifying target.
    details:
    - When O(manager_password) or O(validate_certificates) is specified for an existing provider,
      the module always predicts C(changed=true) because the API does not return these values.
      All other fields are compared accurately.
    - ObjectScale's LDAP connectivity test (when O(disable=false)) is not run in check mode, so a
      create or update predicted as a change can still fail on connectivity.
  diff_mode:
    support: partial
    description: Will return details on what has changed (or possibly needs changing in check mode), when in diff mode.
    details:
    - O(manager_password) is shown as C(<REDACTED>) in C(diff.after) and never in cleartext; it
      is never in C(diff.before) because the API does not return it.
    - O(validate_certificates) appears only in C(diff.after), for the same reason.

options:
  name:
    description:
    - Name of the authentication provider. Used to identify the provider.
    type: str
    required: true
  description:
    description:
    - Description of the authentication provider.
    - Required when creating a provider.
    type: str
  mode:
    description:
    - Type of the authentication provider.
    - Required when creating a provider.
    - Cannot be changed on an existing provider; a different value is ignored with a warning.
    type: str
    choices: [ldap, ad]
  server_urls:
    description:
    - LDAP or LDAPS URLs of the directory servers.
    - Required when creating a provider.
    - On an existing provider the URLs are converged to exactly this list.
    type: list
    elements: str
  domains:
    description:
    - Domains handled by the provider.
    - Required when creating a provider.
    - On an existing provider the domains are converged to exactly this list.
    type: list
    elements: str
  manager_dn:
    description:
    - Distinguished name of the bind (manager) user.
    - Required when creating a provider.
    type: str
  manager_password:
    description:
    - Password of the bind (manager) user.
    - Required when creating a provider.
    - Not logged; shown as C(<REDACTED>) in diff output and never returned.
    - The API never returns this value, so specifying it on an existing provider always
      sends it and reports a change.
    - Required to modify a provider that is (or becomes) enabled, because ObjectScale
      re-validates the bind credentials on every update.
    type: str
  search_base:
    description:
    - Base distinguished name for user searches.
    - Required when creating a provider.
    type: str
  search_filter:
    description:
    - Filter used to search for users, for example C(uid=%U).
    - Required when creating a provider.
    type: str
  search_scope:
    description:
    - Scope of the user search.
    - Required when creating a provider.
    type: str
    choices: [ONELEVEL, SUBTREE]
  group_attribute:
    description:
    - Attribute used to identify group membership, for example C(CN).
    - Groups are matched by the value of this attribute, both in O(group_whitelist_values) and for
      management users mapped to an AD/LDAP group.
    - For Active Directory use C(CN). With C(memberOf), users do not get access through a
      management user mapped to their AD group.
    - Required when creating a provider.
    - Cannot be changed on an existing provider; a different value fails the module before any
      update is sent. To change it, delete and recreate the provider.
    - Compared case-insensitively, as ObjectScale does; a case-only difference is not a change.
    type: str
  validate_certificates:
    description:
    - Whether ObjectScale validates the certificates of LDAPS servers.
    - Defaults to C(true) when creating a provider.
    - The API never returns this value, so specifying it on an existing provider always
      sends it and reports a change.
    type: bool
  group_whitelist_values:
    description:
    - Groups that ObjectScale takes into account for a user, for example C(*Admin*). Wildcards
      are allowed.
    - Only listed groups grant access through management users mapped to an AD/LDAP group; a
      user whose mapped group is not listed cannot sign in through that group.
    - The list does not restrict users mapped individually as management users.
    - An empty list makes ObjectScale take all of a user's groups into account. This is a security
      consideration, see the notes.
    - A change can take several seconds to affect sign-in.
    - On an existing provider the values are converged to exactly this list.
    type: list
    elements: str
  group_object_classes:
    description:
    - LDAP object classes that identify group entries, for example C(group) or C(groupOfNames).
    - On an existing provider the values are converged to exactly this list.
    type: list
    elements: str
  group_member_attributes:
    description:
    - LDAP attributes that list group members, for example C(member).
    - On an existing provider the values are converged to exactly this list.
    type: list
    elements: str
  disable:
    description:
    - Whether the provider is disabled.
    - Defaults to C(false) when creating a provider.
    - When C(false), ObjectScale tests connectivity to the servers on create and update.
    type: bool
  state:
    description: Desired state of the authentication provider.
    type: str
    choices: [present, absent]
    default: present
notes:
- This module supports C(check_mode).
- O(timeout) applies to each authentication provider API request attempt; the HTTP client may
  retry a failed connection, so a failing call can take longer than O(timeout) in total.
  Logging in to an unreachable ObjectScale host is not bounded by it.
- 'Troubleshooting - C(Connection to LDAP server [...] failed): ObjectScale could not reach a
  server in O(server_urls). Check the scheme (C(ldap://) or C(ldaps://)), host and port, and that
  ObjectScale can route to the server, or set O(disable=true) to create the provider without the
  connectivity test.'
- 'Troubleshooting - authentication failures: ObjectScale binds with O(manager_dn) and
  O(manager_password) when it tests connectivity. Check the bind DN, the password, and
  O(search_base).'
- 'Troubleshooting - C(group_attribute cannot be changed on an existing authentication provider):
  O(group_attribute) is immutable. Delete the provider and create it again with the new value.'
- 'Troubleshooting - C(Operation requires SECURITY_ADMIN role): the O(objectscale_username)
  account lacks the role. ObjectScale reports this as C(Insufficient permissions for user ...).'
- 'Troubleshooting - C(manager_password is required to modify authentication provider ...):
  ObjectScale re-validates an enabled provider on every update, so updates need O(manager_password).'
- O(group_whitelist_values) filters the groups ObjectScale takes into account, so it only affects
  access granted through management users mapped to AD/LDAP groups. An empty list takes all
  groups into account.
- Security - an empty O(group_whitelist_values) is the default. Every AD/LDAP group that is mapped as a
  management user then grants access to its members, so list only the groups that may sign in.
'''

EXAMPLES = r'''
- name: Create an LDAP authentication provider
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
    description: Corporate LDAP
    mode: ldap
    server_urls:
      - ldaps://ldap.example.com:636
    domains:
      - example.com
    manager_dn: cn=admin,dc=example,dc=com
    manager_password: "{{ ldap_bind_password }}"
    search_base: dc=example,dc=com
    search_filter: uid=%U
    search_scope: SUBTREE
    group_attribute: CN
    state: present

- name: Create an Active Directory provider with group whitelisting
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ad
    description: Corporate Active Directory
    mode: ad
    server_urls:
      - ldaps://ad.corp.com:636
    domains:
      - corp.com
    manager_dn: cn=svc-objectscale,ou=service,dc=corp,dc=com
    manager_password: "{{ ad_bind_password }}"
    search_base: dc=corp,dc=com
    search_filter: sAMAccountName=%U
    search_scope: SUBTREE
    group_attribute: CN
    group_object_classes:
      - group
    group_member_attributes:
      - member
    group_whitelist_values:
      - "*Admin*"
      - "*Storage*"
    state: present

- name: Update the search base of an enabled provider (needs manager_password)
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
    search_base: ou=users,dc=example,dc=com
    manager_password: "{{ ldap_bind_password }}"
    state: present

- name: Converge the AD group whitelist to exactly these groups
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ad
    group_whitelist_values:
      - "*Admin*"
      - "*Operators*"
    manager_password: "{{ ad_bind_password }}"
    state: present

- name: Preview a change in check mode with a diff
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
    domains:
      - example.com
      - emea.example.com
    manager_password: "{{ ldap_bind_password }}"
  check_mode: true
  diff: true

- name: Disable a provider (no connectivity test, no manager_password needed)
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
    disable: true

- name: Delete an authentication provider
  dellemc.objectscale.authn_provider:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
    state: absent
'''

RETURN = r'''
changed:
    description: Whether the resource was changed.
    returned: always
    type: bool
    sample: true
diff:
    description:
    - Provider state before and after the operation (predicted in check mode).
    - C(before) is empty for a create and C(after) is empty for a delete.
    returned: when diff mode is enabled and the provider changed
    type: dict
    sample:
        before:
            search_base: "dc=example,dc=com"
        after:
            search_base: "ou=users,dc=example,dc=com"
authn_provider_details:
    description:
    - Authentication provider details after the operation.
    - C(manager_password) is never returned.
    returned: when the provider exists
    type: dict
    contains:
        id:
            description: Identifier of the provider.
            type: str
        creation_time:
            description:
            - Creation time reported by ObjectScale (epoch milliseconds).
            - Always present; C(null) when ObjectScale does not report it (ObjectScale 4.4 does not).
            type: int
        name:
            description: Name of the provider.
            type: str
        description:
            description: Description of the provider.
            type: str
        mode:
            description: Type of the provider.
            type: str
        server_urls:
            description: LDAP or LDAPS URLs of the directory servers.
            type: list
            elements: str
        domains:
            description: Domains handled by the provider.
            type: list
            elements: str
        manager_dn:
            description: Distinguished name of the bind user.
            type: str
        search_base:
            description: Base distinguished name for user searches.
            type: str
        search_filter:
            description: Filter used to search for users.
            type: str
        search_scope:
            description: Scope of the user search.
            type: str
        group_attribute:
            description: Attribute used to identify group membership.
            type: str
        group_whitelist_values:
            description: Groups that ObjectScale takes into account for a user.
            type: list
            elements: str
        group_object_classes:
            description: LDAP group object classes.
            type: list
            elements: str
        group_member_attributes:
            description: LDAP group member attributes.
            type: list
            elements: str
        disable:
            description: Whether the provider is disabled.
            type: bool
    sample:
        id: "urn:AuthProvider:bbea1fad-8e21-4a0f-b4d9-99b7a897ed75"
        name: "corp-ldap"
        description: "Corporate LDAP"
        mode: "ldap"
        server_urls: ["ldaps://ldap.example.com:636"]
        domains: ["example.com"]
        manager_dn: "cn=admin,dc=example,dc=com"
        search_base: "dc=example,dc=com"
        search_filter: "uid=%U"
        search_scope: "SUBTREE"
        group_attribute: "CN"
        group_whitelist_values: []
        group_object_classes: []
        group_member_attributes: []
        disable: false
'''

from typing import Any, Dict, List, Optional, Tuple

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils
from ansible_collections.dellemc.objectscale.plugins.module_utils.utils import HAS_OBJECTSCALE_CLIENT
from ansible_collections.dellemc.objectscale.plugins.module_utils import client_compat  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.module_utils.authn_provider_utils import (
    READ_ROLES, WRITE_ROLES, api_error_message,
)

try:
    from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.api.auth_provider_api import (
        AuthProviderApi,
    )
    from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.models.auth_provider_service_create_provider_request import (  # noqa: E501
        AuthProviderServiceCreateProviderRequest,
    )
    from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.models.auth_provider_service_update_provider_request import (  # noqa: E501
        AuthProviderServiceUpdateProviderRequest,
    )
except Exception:
    AuthProviderApi = None  # type: ignore[assignment,misc]
    AuthProviderServiceCreateProviderRequest = None  # type: ignore[assignment,misc]
    AuthProviderServiceUpdateProviderRequest = None  # type: ignore[assignment,misc]


# Fields ObjectScale rejects a create without ("Required parameter X was missing or empty").
CREATE_REQUIRED_FIELDS = (
    'mode', 'description', 'server_urls', 'domains', 'manager_dn', 'manager_password',
    'search_base', 'search_filter', 'search_scope', 'group_attribute',
)
GROUP_LIST_FIELDS = ('group_whitelist_values', 'group_object_classes', 'group_member_attributes')
CREATE_FIELDS = CREATE_REQUIRED_FIELDS + ('name', 'validate_certificates', 'disable') + GROUP_LIST_FIELDS
# Scalars compared against the current provider and sent on update only when they differ.
SCALAR_UPDATE_FIELDS = ('description', 'manager_dn', 'search_base', 'search_filter', 'search_scope', 'disable')
# List parameters converged through the API's {add, remove} change objects.
LIST_UPDATE_FIELDS = (
    ('server_urls', 'server_url_changes'),
    ('domains', 'domain_changes'),
    ('group_whitelist_values', 'group_whitelist_value_changes'),
    ('group_object_classes', 'group_object_class_changes'),
    ('group_member_attributes', 'group_member_attribute_changes'),
)
# Never returned by the API, so always sent (and reported as a change) when specified.
ALWAYS_SEND_FIELDS = ('manager_password', 'validate_certificates')
# ObjectScale re-validates an enabled provider on every update and rejects the PUT unless these
# fields and manager_password are present. group_attribute is sent with its current, stored value
# (it cannot change): without it ObjectScale rejects updates of enabled AD providers with
# "The group attribute null could not be found in AD schema".
ENABLED_UPDATE_CONTEXT_FIELDS = ('mode', 'manager_dn', 'search_base', 'group_attribute')
SECRET_FIELDS = ('manager_password',)
REDACTED_VALUE = '<REDACTED>'
GROUP_ATTRIBUTE_IMMUTABLE_MSG = ("group_attribute cannot be changed on an existing authentication provider. "
                                 "To use a different group_attribute, delete and recreate the provider.")


class AuthnProvider(object):
    """Class with operations on ObjectScale authentication providers."""

    _build_api_payload = staticmethod(client_compat.build_api_payload)

    def __init__(self) -> None:
        """Create the Ansible module and connect to ObjectScale (fails the module on error)."""
        self.module_params = utils.get_objectscale_management_host_parameters()
        self.module_params.update(self.get_authn_provider_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
        )

        if not HAS_OBJECTSCALE_CLIENT:
            self.module.exit_json(
                failed=True,
                msg="The objectscale_client Python package is required. "
                    "Install it with: pip install pydantic urllib3 python-dateutil",
            )
            return  # pylint: disable=unreachable

        if AuthProviderApi is None:
            self.module.exit_json(
                failed=True,
                msg="ObjectScale Auth Provider API client is unavailable. Rebuild/install objectscale_client.",
            )
            return  # pylint: disable=unreachable

        try:
            self.api_client = utils.get_objectscale_connection(self.module.params)
            self.authn_api = AuthProviderApi(self.api_client)
        except Exception as e:
            self.module.exit_json(failed=True, msg="Failed to connect to ObjectScale: %s" % str(e))
            return  # pylint: disable=unreachable

    @staticmethod
    def get_authn_provider_parameters() -> Dict[str, Dict[str, Any]]:
        """Return the module-specific argument spec.

        Returns:
            Argument spec entries keyed by parameter name.
        """
        return {
            'name': {'type': 'str', 'required': True},
            'description': {'type': 'str'},
            'mode': {'type': 'str', 'choices': ['ldap', 'ad']},
            'server_urls': {'type': 'list', 'elements': 'str'},
            'domains': {'type': 'list', 'elements': 'str'},
            'manager_dn': {'type': 'str'},
            'manager_password': {'type': 'str', 'no_log': True},
            'search_base': {'type': 'str'},
            'search_filter': {'type': 'str'},
            'search_scope': {'type': 'str', 'choices': ['ONELEVEL', 'SUBTREE']},
            'group_attribute': {'type': 'str'},
            'validate_certificates': {'type': 'bool'},
            'disable': {'type': 'bool'},
            'group_whitelist_values': {'type': 'list', 'elements': 'str'},
            'group_object_classes': {'type': 'list', 'elements': 'str'},
            'group_member_attributes': {'type': 'list', 'elements': 'str'},
            'state': {'type': 'str', 'choices': ['present', 'absent'], 'default': 'present'},
        }

    def _fail(self, msg: str) -> None:
        """Fail the module with the given message."""
        self.module.exit_json(failed=True, msg=msg)

    def _api_error(self, error: Exception, server_urls: Optional[List[str]] = None,
                   required_roles: str = WRITE_ROLES) -> str:
        """Return an actionable message for an API exception (see authn_provider_utils).

        Args:
            error: Exception raised by the generated client.
            server_urls: Server URLs the request used, added to connectivity failures.
            required_roles: Roles named when the error is a permission error.

        Returns:
            The error message.
        """
        return api_error_message(error, server_urls, required_roles)

    def get_provider_details(self, name: str) -> Optional[Dict[str, Any]]:
        """Look up a provider by name (list, then get by id).

        Args:
            name: Provider name.

        Returns:
            Provider details, or None when no provider has that name.
        """
        try:
            timeout = self.module.params.get('timeout')
            listing = self.authn_api.auth_provider_service_list_providers(_request_timeout=timeout).to_dict()
            match = next((p for p in listing.get('authnprovider') or [] if p.get('name') == name), None)
            if match is None:
                return None
            return self.authn_api.auth_provider_service_get_provider(
                id=match['id'], _request_timeout=timeout).to_dict()
        except Exception as e:
            self._fail("Getting authentication provider %s details failed with error: %s"
                       % (name, self._api_error(e, required_roles=READ_ROLES)))
        return None

    def validate_create_params(self, params: Dict[str, Any]) -> None:
        """Fail before any API call if a field ObjectScale requires on create is missing.

        Args:
            params: Module parameters.
        """
        missing = [f for f in CREATE_REQUIRED_FIELDS if params.get(f) in (None, '', [])]
        if missing:
            self._fail("The following parameters are required to create authentication provider %s: %s."
                       % (params['name'], ', '.join(missing)))

    @staticmethod
    def get_create_payload(params: Dict[str, Any]) -> Dict[str, Any]:
        """Build the create request body: declared fields plus the create-time defaults.

        Args:
            params: Module parameters.

        Returns:
            The create request body (validate_certificates defaults to true, disable to false).
        """
        payload = {f: params.get(f) for f in CREATE_FIELDS if params.get(f) is not None}
        payload['validate_certificates'] = params.get('validate_certificates') is not False
        payload['disable'] = bool(params.get('disable'))
        return payload

    def create_provider(self, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create the provider; validate_certificates defaults to true and disable to false.

        Args:
            params: Module parameters.

        Returns:
            Details of the created provider.
        """
        payload = self.get_create_payload(params)
        try:
            request = self._build_api_payload(AuthProviderServiceCreateProviderRequest, payload)
            resp = self.authn_api.auth_provider_service_create_provider(
                auth_provider_service_create_provider_request=request,
                _request_timeout=self.module.params.get('timeout'),
            )
            return resp.to_dict() if hasattr(resp, 'to_dict') else resp
        except Exception as e:
            self._fail("Creating authentication provider %s failed with error: %s"
                       % (params['name'], self._api_error(e, params.get('server_urls'))))
        return None

    @staticmethod
    def list_changes(current: Optional[List[str]], desired: List[str]) -> Optional[Dict[str, List[str]]]:
        """Compute the change object that converges a list field.

        Args:
            current: Current values (None is treated as empty).
            desired: Declared values; order and duplicates are ignored.

        Returns:
            A dict with 'add' and/or 'remove' lists, or None when nothing differs.
        """
        current = current or []
        add = [v for i, v in enumerate(desired) if v not in current and v not in desired[:i]]
        remove = [v for v in current if v not in desired]
        changes = {}
        if add:
            changes['add'] = add
        if remove:
            changes['remove'] = remove
        return changes or None

    def get_modify_payload(self, details: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        """Build the update request body for the fields that differ.

        Fails if group_attribute differs from the current value (it is immutable). For a provider
        that stays enabled, the bind context ObjectScale needs to re-validate it is added and
        manager_password is required (the module fails without it).

        Args:
            details: Current provider details.
            params: Module parameters.

        Returns:
            The update request body; empty when nothing differs.
        """
        self._check_immutable_fields(details, params)
        payload = self.get_changed_fields(details, params)
        disable = params['disable'] if params.get('disable') is not None else details.get('disable')
        if payload and not disable:
            self._add_enabled_update_context(details, params, payload)
        return payload

    def _check_immutable_fields(self, details: Dict[str, Any], params: Dict[str, Any]) -> None:
        """Fail on a group_attribute change and warn that a mode change is ignored.

        Args:
            details: Current provider details.
            params: Module parameters.
        """
        # ObjectScale compares group_attribute case-insensitively (LDAP attribute names are), so a
        # case-only difference is not a change.
        desired_attr = params.get('group_attribute')
        if desired_attr is not None and desired_attr.lower() != (details.get('group_attribute') or '').lower():
            self._fail(GROUP_ATTRIBUTE_IMMUTABLE_MSG)
        if params.get('mode') is not None and params['mode'] != details.get('mode'):
            self.module.warn("mode cannot be changed on existing authentication provider %s (current: %s); "
                             "the declared value is ignored." % (params['name'], details.get('mode')))

    @classmethod
    def get_changed_fields(cls, details: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        """Collect the declared scalar, list and always-sent fields that differ.

        Args:
            details: Current provider details.
            params: Module parameters.

        Returns:
            The update request body for the changed fields; empty when nothing differs.
        """
        payload: Dict[str, Any] = {}
        for field in SCALAR_UPDATE_FIELDS:
            if params.get(field) is not None and params[field] != details.get(field):
                payload[field] = params[field]
        for field, changes_key in LIST_UPDATE_FIELDS:
            if params.get(field) is not None:
                changes = cls.list_changes(details.get(field), params[field])
                if changes:
                    payload[changes_key] = changes
        for field in ALWAYS_SEND_FIELDS:
            if params.get(field) is not None:
                payload[field] = params[field]
        return payload

    def _add_enabled_update_context(self, details: Dict[str, Any], params: Dict[str, Any],
                                    payload: Dict[str, Any]) -> None:
        """Require manager_password and add the bind context an enabled provider needs.

        Args:
            details: Current provider details.
            params: Module parameters.
            payload: Update request body, extended in place.
        """
        if params.get('manager_password') is None:
            self._fail("manager_password is required to modify authentication provider %s because it "
                       "is enabled and ObjectScale re-validates the bind credentials on every update."
                       % params['name'])
        for field in ENABLED_UPDATE_CONTEXT_FIELDS:
            payload.setdefault(field, details.get(field))

    def modify_provider(self, name: str, provider_id: str, payload: Dict[str, Any],
                        server_urls: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
        """Send the update request.

        Args:
            name: Provider name (for error messages).
            provider_id: Provider identifier.
            payload: Update request body from get_modify_payload.
            server_urls: Server URLs in effect after the update, for error messages.

        Returns:
            Details of the updated provider.
        """
        try:
            request = self._build_api_payload(AuthProviderServiceUpdateProviderRequest, payload)
            resp = self.authn_api.auth_provider_service_update_provider(
                id=provider_id,
                auth_provider_service_update_provider_request=request,
                _request_timeout=self.module.params.get('timeout'),
            )
            return resp.to_dict() if hasattr(resp, 'to_dict') else resp
        except Exception as e:
            self._fail("Modifying authentication provider %s failed with error: %s"
                       % (name, self._api_error(e, server_urls)))
        return None

    def delete_provider(self, name: str, provider_id: str) -> None:
        """Delete the provider.

        Args:
            name: Provider name (for error messages).
            provider_id: Provider identifier.
        """
        try:
            self.authn_api.auth_provider_service_delete_provider(
                id=provider_id, _request_timeout=self.module.params.get('timeout'))
        except Exception as e:
            self._fail("Deleting authentication provider %s failed with error: %s"
                       % (name, self._api_error(e)))

    @staticmethod
    def get_update_diff_after(before: Dict[str, Any], params: Dict[str, Any],
                              payload: Dict[str, Any]) -> Dict[str, Any]:
        """Project the provider state after an update.

        Args:
            before: Current public provider details.
            params: Module parameters.
            payload: Update request body from get_modify_payload.

        Returns:
            The expected provider state, with manager_password redacted.
        """
        after = dict(before)
        for field in SCALAR_UPDATE_FIELDS:
            if field in payload:
                after[field] = payload[field]
        for field, changes_key in LIST_UPDATE_FIELDS:
            if changes_key in payload:
                after[field] = list(dict.fromkeys(params[field]))
        if 'manager_password' in payload:
            after['manager_password'] = REDACTED_VALUE
        if 'validate_certificates' in payload:
            after['validate_certificates'] = payload['validate_certificates']
        return after

    @staticmethod
    def _public_details(details: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Remove secret fields from provider details before they are returned.

        Args:
            details: Provider details, or None.

        Returns:
            The details without secret fields and with a creation_time key (None when the API
            does not report it), or the input when empty.
        """
        if not details:
            return details
        public = {k: v for k, v in details.items() if k not in SECRET_FIELDS}
        public.setdefault('creation_time', None)
        return public

    def _remove(self, name: str, details: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Delete an existing provider (skipped in check mode) and mark the result changed.

        Args:
            name: Provider name.
            details: Current provider details.
            result: Module result, updated in place.
        """
        if not self.module.check_mode:
            self.delete_provider(name, details['id'])
        result['changed'] = True

    def _create(self, params: Dict[str, Any],
                result: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Dict[str, Any]]:
        """Validate and create a provider (skipped in check mode) and mark the result changed.

        Args:
            params: Module parameters.
            result: Module result, updated in place.

        Returns:
            The created provider details (None in check mode) and the diff 'after' state.
        """
        self.validate_create_params(params)
        diff_after = self.get_create_payload(params)
        diff_after['manager_password'] = REDACTED_VALUE
        details = None
        if not self.module.check_mode:
            details = self.create_provider(params)
        result['changed'] = True
        return details, diff_after

    def _update(self, details: Dict[str, Any], params: Dict[str, Any], diff_before: Dict[str, Any],
                result: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Dict[str, Any]]:
        """Update the provider when a declared field differs (skipped in check mode).

        Args:
            details: Current provider details.
            params: Module parameters.
            diff_before: Current public provider details.
            result: Module result, updated in place.

        Returns:
            The provider details after the update (unchanged in check mode or when nothing
            differs) and the diff 'after' state (empty when nothing differs).
        """
        payload = self.get_modify_payload(details, params)
        if not payload:
            return details, {}
        diff_after = self.get_update_diff_after(diff_before, params, payload)
        if not self.module.check_mode:
            server_urls = params.get('server_urls') or details.get('server_urls')
            details = self.modify_provider(params['name'], details['id'], payload, server_urls)
        result['changed'] = True
        return details, diff_after

    def perform_module_operation(self) -> None:
        """Create, update or delete the provider according to the parameters, then exit.

        In check mode all reads and validations run, but no create, update or delete is sent;
        the result reports the change that would be made. In diff mode a before/after diff is
        attached when something changed; it is computed from the current state and the declared
        values, so check mode and real runs produce the same diff.
        """
        result: Dict[str, Any] = {'changed': False, 'authn_provider_details': None}
        params = self.module.params
        name = params['name']

        details = self.get_provider_details(name)
        diff_before = self._public_details(details) or {}
        diff_after: Dict[str, Any] = {}
        if params['state'] == 'absent':
            if details is not None:
                self._remove(name, details, result)
                details = None
        elif details is None:
            details, diff_after = self._create(params, result)
        else:
            details, diff_after = self._update(details, params, diff_before, result)

        result['authn_provider_details'] = self._public_details(details)
        if self.module._diff and result['changed']:
            result['diff'] = {'before': diff_before, 'after': diff_after}
        self.module.exit_json(**result)


def main() -> None:
    """Run the authn_provider module."""
    obj = AuthnProvider()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
