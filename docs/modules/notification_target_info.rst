.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
.. _dellemc.objectscale.notification_target_info:

********************************
dellemc.objectscale.notification_target_info
********************************

**Query webhook notification targets on Dell ObjectScale**

.. contents::
   :local:
   :depth: 2

Synopsis
========

- Retrieves webhook notification target details from the ``/rest/v1/object-webhook-targets`` REST API.
- Supports filtering by name or namespace, or listing all targets in a namespace.
- Returns the ``id``, ``name``, ``url``, ``comment``, ``is_enabled``, ``status``, ``pre_backoff_retries`` and ``backoff_retries`` fields.
- The ``auth_token`` and ``ca_certificate`` fields are never returned by the API; the module indicates whether they are set via ``auth_token_set`` and ``ca_certificate_set`` booleans.
- Supports pagination with ``limit`` and ``resume_token`` for large result sets.

Parameters
==========

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Parameter
     - Comments
   * - ``objectscale_host``
     - IP address or FQDN of the ObjectScale management endpoint. (Required)
   * - ``objectscale_port``
     - Port number for the ObjectScale management endpoint. (int, default: 4443)
   * - ``objectscale_username``
     - Username for authenticating with ObjectScale. (Required)
   * - ``objectscale_password``
     - Password for authenticating with ObjectScale. (Required, no_log)
   * - ``validate_certs``
     - Whether to verify SSL certificates. (bool, default: true)
   * - ``timeout``
     - HTTP request timeout in seconds. (int, default: 30)
   * - ``name``
     - Name of the webhook notification target to retrieve. If specified, only the target with this name is returned. (Optional)
   * - ``namespace``
     - ObjectScale namespace to query. Sent as the ``x-emc-namespace`` header; targets are isolated per namespace. (Required)
   * - ``limit``
     - Maximum number of targets to return. If not specified, all targets in the namespace are returned. (int)
   * - ``resume_token``
     - Token to resume a paginated query from a previous result. Use the ``resume_token`` value from a prior call to continue listing. (Optional)

Notes
=====

- Roles. Query operations require the ``SYSTEM_ADMIN``, ``NAMESPACE_ADMIN`` or ``SYSTEM_MONITOR`` role. A 403 from the cluster fails with ``Insufficient permissions`` and names the roles required for webhook target read operations.
- The ``name`` parameter is optional. When specified, the module performs a direct lookup by name. When omitted, the module lists all targets in the namespace.
- ``auth_token`` and ``ca_certificate`` are never returned by the API. The module replaces them with ``auth_token_set`` and ``ca_certificate_set`` booleans in the return value to indicate whether they are configured.
- Pagination. Use ``limit`` to control the page size and ``resume_token`` to iterate through large result sets. The ``resume_token`` is included in the return value when there are more results than the limit.
- Version compatibility. Supports ObjectScale 4.4 and 4.3, and Ansible 2.18 and 2.17 (n and n-1 for both, per ``meta/runtime.yml``'s ``requires_ansible: ">=2.16.0"``). The ``/rest/v1/object-webhook-targets`` API is unchanged between ObjectScale 4.3 and 4.4; no version-specific behavior exists in this module.
- ``auth_token_set``/``ca_certificate_set`` always report ``false`` from this module. Verified against live ObjectScale 4.4 and 4.3 arrays — the API never returns any field or indicator for ``auth_token``/``ca_certificate`` on ``GET``, even for a target where either was just configured with ``notification_target``. There is no way for a query-only module to determine whether these are actually set; use ``notification_target`` in the same task run that configures them if this needs to be known accurately.

Examples
========

.. code-block:: yaml

   - name: Get a specific webhook notification target by name
     dellemc.objectscale.notification_target_info:
       objectscale_host: "{{ objectscale_host }}"
       objectscale_username: "{{ objectscale_username }}"
       objectscale_password: "{{ objectscale_password }}"
       validate_certs: false
       name: pagerdutyalerts
       namespace: production
     register: target_info

   - name: List all webhook notification targets in a namespace
     dellemc.objectscale.notification_target_info:
       objectscale_host: "{{ objectscale_host }}"
       objectscale_username: "{{ objectscale_username }}"
       objectscale_password: "{{ objectscale_password }}"
       validate_certs: false
       namespace: production
     register: all_targets

   - name: List targets with pagination
     dellemc.objectscale.notification_target_info:
       objectscale_host: "{{ objectscale_host }}"
       objectscale_username: "{{ objectscale_username }}"
       objectscale_password: "{{ objectscale_password }}"
       validate_certs: false
       namespace: production
       limit: 10
     register: first_page

   - name: Continue listing with resume token
     dellemc.objectscale.notification_target_info:
       objectscale_host: "{{ objectscale_host }}"
       objectscale_username: "{{ objectscale_username }}"
       objectscale_password: "{{ objectscale_password }}"
       validate_certs: false
       namespace: production
       limit: 10
       resume_token: "{{ first_page.resume_token }}"
     register: second_page

Return Values
=============

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Key
     - Description
   * - ``changed``
     - Always false for info modules. (bool)
   * - ``notification_targets``
     - List of webhook notification targets. Each target contains ``id``, ``name``, ``url``, ``comment``, ``is_enabled``, ``status``, ``pre_backoff_retries``, ``backoff_retries``, ``auth_token_set`` and ``ca_certificate_set``. (list)
   * - ``resume_token``
     - Token to resume pagination if more results are available. Present only when there are additional results beyond the current page. (string)
