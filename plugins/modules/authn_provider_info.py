#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible info module for LDAP/AD authentication providers on Dell ObjectScale."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: authn_provider_info

version_added: '1.1.0'

short_description: Gathers information about LDAP/AD authentication providers on Dell ObjectScale

description:
- Lists all authentication providers, or returns the provider with a given name or
  identifier, via the C(/vdc/admin/authnproviders) REST API.
- C(manager_password) is never returned.
- C(Read) operations require any one of I(SECURITY_ADMIN), I(SYSTEM_ADMIN), or
  I(SYSTEM_MONITOR) roles.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

extends_documentation_fragment:
  - dellemc.objectscale.objectscale

attributes:
  check_mode:
    support: full
    description: Can run in check mode; the module never modifies the target.
  diff_mode:
    support: N/A
    description: This module does not return diff information (read-only info module).

options:
  name:
    description:
    - Name of the provider to return.
    - Mutually exclusive with I(id).
    type: str
  id:
    description:
    - Identifier of the provider to return.
    - Mutually exclusive with I(name).
    type: str
notes:
- When neither I(name) nor I(id) is given, all providers are returned.
- An unknown I(name) or I(id) returns an empty list rather than failing.
- This module supports C(check_mode).
- O(timeout) applies to each authentication provider API request attempt; the HTTP client may retry a failed
  connection, so a failing call can take longer than O(timeout) in total. Logging in to an unreachable
  ObjectScale host is not bounded by it.
'''

EXAMPLES = r'''
- name: List all authentication providers
  dellemc.objectscale.authn_provider_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
  register: all_providers

- name: Get an authentication provider by name
  dellemc.objectscale.authn_provider_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    name: corp-ldap
  register: corp_ldap

- name: Get an authentication provider by identifier
  dellemc.objectscale.authn_provider_info:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    id: "urn:AuthProvider:bbea1fad-8e21-4a0f-b4d9-99b7a897ed75"
  register: provider_by_id
'''

RETURN = r'''
changed:
    description: Always false for info modules.
    returned: always
    type: bool
    sample: false
authn_providers:
    description:
    - Matching authentication providers; empty when none match.
    - C(manager_password) is never returned.
    returned: always
    type: list
    elements: dict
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
    - id: "urn:AuthProvider:bbea1fad-8e21-4a0f-b4d9-99b7a897ed75"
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

from typing import Any, Dict, List, Optional

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils
from ansible_collections.dellemc.objectscale.plugins.module_utils.utils import HAS_OBJECTSCALE_CLIENT
from ansible_collections.dellemc.objectscale.plugins.module_utils.authn_provider_utils import (
    READ_ROLES, api_error_message,
)

try:
    from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.api.auth_provider_api import (
        AuthProviderApi,
    )
except Exception:
    AuthProviderApi = None  # type: ignore[assignment,misc]


SECRET_FIELDS = ('manager_password',)


class AuthnProviderInfo(object):
    """Read-only operations on ObjectScale authentication providers."""

    def __init__(self) -> None:
        """Create the Ansible module and connect to ObjectScale (fails the module on error)."""
        self.module_params = utils.get_objectscale_management_host_parameters()
        self.module_params.update(self.get_authn_provider_info_parameters())
        self.module = AnsibleModule(
            argument_spec=self.module_params,
            mutually_exclusive=[('name', 'id')],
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
    def get_authn_provider_info_parameters() -> Dict[str, Dict[str, Any]]:
        """Return the module-specific argument spec.

        Returns:
            Argument spec entries keyed by parameter name.
        """
        return {
            'name': {'type': 'str'},
            'id': {'type': 'str'},
        }

    def _fail(self, msg: str) -> None:
        """Fail the module with the given message."""
        self.module.exit_json(failed=True, msg=msg)

    def get_provider(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """Return one provider's details with secrets removed.

        Args:
            provider_id: Provider identifier.

        Returns:
            Provider details (creation_time is None when the API does not report it), or None
            when the identifier does not exist (HTTP 404).
        """
        try:
            details = self.authn_api.auth_provider_service_get_provider(
                id=provider_id, _request_timeout=self.module.params.get('timeout')).to_dict()
        except Exception as e:
            if str(getattr(e, 'status', '')) == '404':
                return None
            self._fail("Getting authentication provider %s failed with error: %s"
                       % (provider_id, api_error_message(e, required_roles=READ_ROLES)))
            return None
        public = {k: v for k, v in details.items() if k not in SECRET_FIELDS}
        public.setdefault('creation_time', None)
        return public

    def list_provider_ids(self, name: Optional[str] = None) -> List[str]:
        """Return the identifiers of all providers, or of those with the given name.

        Args:
            name: Optional provider name to filter on.

        Returns:
            Provider identifiers in API order.
        """
        try:
            listing = self.authn_api.auth_provider_service_list_providers(
                _request_timeout=self.module.params.get('timeout')).to_dict()
        except Exception as e:
            self._fail("Listing authentication providers failed with error: %s"
                       % api_error_message(e, required_roles=READ_ROLES))
            return []
        return [p['id'] for p in listing.get('authnprovider') or [] if name is None or p.get('name') == name]

    def perform_module_operation(self) -> None:
        """Return the matching providers, then exit."""
        params = self.module.params
        if params.get('id') == '':
            self._fail("id must not be empty.")
        ids = [params['id']] if params.get('id') is not None else self.list_provider_ids(params.get('name'))
        providers = [p for p in (self.get_provider(i) for i in ids) if p is not None]
        self.module.exit_json(changed=False, authn_providers=providers)


def main() -> None:
    """Run the authn_provider_info module."""
    obj = AuthnProviderInfo()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
