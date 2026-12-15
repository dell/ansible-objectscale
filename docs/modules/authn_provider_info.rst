.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.

.. _authn_provider_info_module:


authn_provider_info -- Gathers information about LDAP/AD authentication providers on Dell ObjectScale
=====================================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Lists all authentication providers, or returns the provider with a given name or identifier, via the :literal:`/vdc/admin/authnproviders` REST API.

:literal:`manager\_password` is never returned.

:literal:`Read` operations require any one of :emphasis:`SECURITY\_ADMIN`\ , :emphasis:`SYSTEM\_ADMIN`\ , or :emphasis:`SYSTEM\_MONITOR` roles.



Requirements
------------
The below requirements are needed on the host that executes this module.

- python \>= 3.12



Parameters
----------

  name (optional, str, None)
    Name of the provider to return.

    Mutually exclusive with :emphasis:`id`.


  id (optional, str, None)
    Identifier of the provider to return.

    Mutually exclusive with :emphasis:`name`.


  objectscale_host (True, str, None)
    IP address or FQDN of the ObjectScale management endpoint.


  objectscale_port (False, int, 4443)
    Port number for the ObjectScale management endpoint.


  objectscale_username (True, str, None)
    Username for authenticating with the ObjectScale management endpoint.


  objectscale_password (True, str, None)
    Password for authenticating with the ObjectScale management endpoint.


  validate_certs (False, bool, True)
    Boolean value to enable or disable SSL certificate verification.

    Set to :literal:`false` when certificates are not trusted.


  timeout (False, int, 30)
    Timeout in seconds for HTTP requests to ObjectScale.





Notes
-----

.. note::
   - When neither :emphasis:`name` nor :emphasis:`id` is given, all providers are returned.
   - An unknown :emphasis:`name` or :emphasis:`id` returns an empty list rather than failing.
   - This module supports :literal:`check\_mode`.
   - :literal:`timeout` applies to each authentication provider API request attempt; the HTTP client may retry a failed connection, so a failing call can take longer than :literal:`timeout` in total. Logging in to an unreachable ObjectScale host is not bounded by it.
   - This module requires the ObjectScale Python client library.
   - The client library is included as part of the collection.
   - All operations are performed using the ObjectScale REST API.
   - SSL certificate verification can be disabled for testing environments.




Examples
--------

.. code-block:: yaml+jinja

    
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



Return Values
-------------

changed (always, bool, False)
  Always false for info modules.


authn_providers (always, list, [{'id': 'urn:AuthProvider:bbea1fad-8e21-4a0f-b4d9-99b7a897ed75', 'name': 'corp-ldap', 'description': 'Corporate LDAP', 'mode': 'ldap', 'server_urls': ['ldaps://ldap.example.com:636'], 'domains': ['example.com'], 'manager_dn': 'cn=admin,dc=example,dc=com', 'search_base': 'dc=example,dc=com', 'search_filter': 'uid=%U', 'search_scope': 'SUBTREE', 'group_attribute': 'CN', 'group_whitelist_values': [], 'group_object_classes': [], 'group_member_attributes': [], 'disable': False}])
  Matching authentication providers; empty when none match.

  :literal:`manager\_password` is never returned.


  id (, str, )
    Identifier of the provider.


  creation_time (, int, )
    Creation time reported by ObjectScale (epoch milliseconds).

    Always present; :literal:`null` when ObjectScale does not report it (ObjectScale 4.4 does not).


  name (, str, )
    Name of the provider.


  description (, str, )
    Description of the provider.


  mode (, str, )
    Type of the provider.


  server_urls (, list, )
    LDAP or LDAPS URLs of the directory servers.


  domains (, list, )
    Domains handled by the provider.


  manager_dn (, str, )
    Distinguished name of the bind user.


  search_base (, str, )
    Base distinguished name for user searches.


  search_filter (, str, )
    Filter used to search for users.


  search_scope (, str, )
    Scope of the user search.


  group_attribute (, str, )
    Attribute used to identify group membership.


  group_whitelist_values (, list, )
    Groups that ObjectScale takes into account for a user.


  group_object_classes (, list, )
    LDAP group object classes.


  group_member_attributes (, list, )
    LDAP group member attributes.


  disable (, bool, )
    Whether the provider is disabled.






Status
------





Authors
~~~~~~~

- Dell Ansible Team (@dell)
- Dell Ansible Team (@dell) <ansible.team@dell.com>

