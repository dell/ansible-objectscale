.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.

.. _authn_provider_module:


authn_provider -- Manages LDAP/AD authentication providers on Dell ObjectScale
==============================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Creates, updates and deletes LDAP and Active Directory authentication providers on the Dell ObjectScale storage system via the :literal:`/vdc/admin/authnproviders` REST API.

Authentication providers are VDC\-scoped.

:literal:`Create`\ , :literal:`Update`\ , and :literal:`Delete` operations require the :emphasis:`SECURITY\_ADMIN` role. Reading providers requires :emphasis:`SECURITY\_ADMIN`\ , :emphasis:`SYSTEM\_ADMIN` or :emphasis:`SYSTEM\_MONITOR`.

Use a least\-privilege service account as the bind (manager) user.



Requirements
------------
The below requirements are needed on the host that executes this module.

- python \>= 3.12



Parameters
----------

  name (True, str, None)
    Name of the authentication provider. Used to identify the provider.


  description (optional, str, None)
    Description of the authentication provider.

    Required when creating a provider.


  mode (optional, str, None)
    Type of the authentication provider.

    Required when creating a provider.

    Cannot be changed on an existing provider; a different value is ignored with a warning.


  server_urls (optional, list, None)
    LDAP or LDAPS URLs of the directory servers.

    Required when creating a provider.

    On an existing provider the URLs are converged to exactly this list.


  domains (optional, list, None)
    Domains handled by the provider.

    Required when creating a provider.

    On an existing provider the domains are converged to exactly this list.


  manager_dn (optional, str, None)
    Distinguished name of the bind (manager) user.

    Required when creating a provider.


  manager_password (optional, str, None)
    Password of the bind (manager) user.

    Required when creating a provider.

    Not logged; shown as :literal:`\<REDACTED\>` in diff output and never returned.

    The API never returns this value, so specifying it on an existing provider always sends it and reports a change.

    Required to modify a provider that is (or becomes) enabled, because ObjectScale re\-validates the bind credentials on every update.


  search_base (optional, str, None)
    Base distinguished name for user searches.

    Required when creating a provider.


  search_filter (optional, str, None)
    Filter used to search for users, for example :literal:`uid=%U`.

    Required when creating a provider.


  search_scope (optional, str, None)
    Scope of the user search.

    Required when creating a provider.


  group_attribute (optional, str, None)
    Attribute used to identify group membership, for example :literal:`CN`.

    Groups are matched by the value of this attribute, both in :literal:`group\_whitelist\_values` and for management users mapped to an AD/LDAP group.

    For Active Directory use :literal:`CN`. With :literal:`memberOf`\ , users do not get access through a management user mapped to their AD group.

    Required when creating a provider.

    Cannot be changed on an existing provider; a different value fails the module before any update is sent. To change it, delete and recreate the provider.

    Compared case\-insensitively, as ObjectScale does; a case\-only difference is not a change.


  validate_certificates (optional, bool, None)
    Whether ObjectScale validates the certificates of LDAPS servers.

    Defaults to :literal:`true` when creating a provider.

    The API never returns this value, so specifying it on an existing provider always sends it and reports a change.


  group_whitelist_values (optional, list, None)
    Groups that ObjectScale takes into account for a user, for example :literal:`\*Admin\*`. Wildcards are allowed.

    Only listed groups grant access through management users mapped to an AD/LDAP group; a user whose mapped group is not listed cannot sign in through that group.

    The list does not restrict users mapped individually as management users.

    An empty list makes ObjectScale take all of a user's groups into account. This is a security consideration, see the notes.

    A change can take several seconds to affect sign\-in.

    On an existing provider the values are converged to exactly this list.


  group_object_classes (optional, list, None)
    LDAP object classes that identify group entries, for example :literal:`group` or :literal:`groupOfNames`.

    On an existing provider the values are converged to exactly this list.


  group_member_attributes (optional, list, None)
    LDAP attributes that list group members, for example :literal:`member`.

    On an existing provider the values are converged to exactly this list.


  disable (optional, bool, None)
    Whether the provider is disabled.

    Defaults to :literal:`false` when creating a provider.

    When :literal:`false`\ , ObjectScale tests connectivity to the servers on create and update.


  state (optional, str, present)
    Desired state of the authentication provider.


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
   - This module supports :literal:`check\_mode`.
   - :literal:`timeout` applies to each authentication provider API request attempt; the HTTP client may retry a failed connection, so a failing call can take longer than :literal:`timeout` in total. Logging in to an unreachable ObjectScale host is not bounded by it.
   - Troubleshooting \- :literal:`Connection to LDAP server [...] failed`\ : ObjectScale could not reach a server in :literal:`server\_urls`. Check the scheme (\ :literal:`ldap://` or :literal:`ldaps://`\ ), host and port, and that ObjectScale can route to the server, or set :literal:`disable=true` to create the provider without the connectivity test.
   - Troubleshooting \- authentication failures: ObjectScale binds with :literal:`manager\_dn` and :literal:`manager\_password` when it tests connectivity. Check the bind DN, the password, and :literal:`search\_base`.
   - Troubleshooting \- :literal:`group\_attribute cannot be changed on an existing authentication provider`\ : :literal:`group\_attribute` is immutable. Delete the provider and create it again with the new value.
   - Troubleshooting \- :literal:`Operation requires SECURITY\_ADMIN role`\ : the :literal:`objectscale\_username` account lacks the role. ObjectScale reports this as :literal:`Insufficient permissions for user ...`.
   - Troubleshooting \- :literal:`manager\_password is required to modify authentication provider ...`\ : ObjectScale re\-validates an enabled provider on every update, so updates need :literal:`manager\_password`.
   - :literal:`group\_whitelist\_values` filters the groups ObjectScale takes into account, so it only affects access granted through management users mapped to AD/LDAP groups. An empty list takes all groups into account.
   - Security \- an empty :literal:`group\_whitelist\_values` is the default. Every AD/LDAP group that is mapped as a management user then grants access to its members, so list only the groups that may sign in.
   - This module requires the ObjectScale Python client library.
   - The client library is included as part of the collection.
   - All operations are performed using the ObjectScale REST API.
   - SSL certificate verification can be disabled for testing environments.




Examples
--------

.. code-block:: yaml+jinja

    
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



Return Values
-------------

changed (always, bool, True)
  Whether the resource was changed.


diff (when diff mode is enabled and the provider changed, dict, {'before': {'search_base': 'dc=example,dc=com'}, 'after': {'search_base': 'ou=users,dc=example,dc=com'}})
  Provider state before and after the operation (predicted in check mode).

  :literal:`before` is empty for a create and :literal:`after` is empty for a delete.


authn_provider_details (when the provider exists, dict, {'id': 'urn:AuthProvider:bbea1fad-8e21-4a0f-b4d9-99b7a897ed75', 'name': 'corp-ldap', 'description': 'Corporate LDAP', 'mode': 'ldap', 'server_urls': ['ldaps://ldap.example.com:636'], 'domains': ['example.com'], 'manager_dn': 'cn=admin,dc=example,dc=com', 'search_base': 'dc=example,dc=com', 'search_filter': 'uid=%U', 'search_scope': 'SUBTREE', 'group_attribute': 'CN', 'group_whitelist_values': [], 'group_object_classes': [], 'group_member_attributes': [], 'disable': False})
  Authentication provider details after the operation.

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

