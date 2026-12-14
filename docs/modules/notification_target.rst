.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
.. _dellemc.objectscale.notification_target:

********************************
dellemc.objectscale.notification_target
********************************

**Manage webhook notification targets on Dell ObjectScale**

.. contents::
   :local:
   :depth: 2

Synopsis
========

- Creates, updates and deletes webhook notification targets through the ``/rest/v1/object-webhook-targets`` REST API.
- Updates are idempotent. ``url``, ``comment``, ``is_enabled``, ``pre_backoff_retries`` and ``backoff_retries`` are compared with the current state; only the fields that differ are sent.
- ``auth_token`` and ``ca_certificate`` are never returned by the API, so they cannot be compared. Whenever either is specified the module sends it and reports ``changed=true``.
- After a successful create or update the module reads the target back and returns the confirmed state.
- Deleting a target that does not exist reports ``changed=false`` and does not fail.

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
     - Name of the webhook notification target. 1-63 characters, letters and digits only. Not editable after creation. (Required)
   * - ``namespace``
     - ObjectScale namespace the target belongs to. Sent as the ``x-emc-namespace`` header; targets are isolated per namespace. (Required)
   * - ``state``
     - Whether the target should exist (``present``) or not (``absent``). (Required, choices: [present, absent])
   * - ``url``
     - Webhook endpoint URL. Required when creating a target. The API never attempts a connection to it (no reachability check), but verified against live ObjectScale 4.4/4.3 arrays, it does require the hostname to be DNS-resolvable — an unresolvable hostname (for example the RFC 2606 ``.test``/``.invalid`` TLDs) fails with a server-side ``Endpoint URL is invalid`` error.
   * - ``auth_token``
     - JWT or opaque token sent in the Authorization header of each notification. Restricted; never returned by the API. (no_log)
   * - ``ca_certificate``
     - PEM-encoded X.509 certificate used to validate the webhook endpoint's server certificate. Restricted; never returned by the API. (no_log)
   * - ``pre_backoff_retries``
     - Pre-backoff retry count of events while the target is offline. 0-10. Returned by the API as a string and compared like any other field. (int)
   * - ``backoff_retries``
     - Backoff retry count of events while the target is offline. 0-23. Returned by the API as a string and compared like any other field. (int)
   * - ``comment``
     - Description of the target. At most 1000 characters. Restricted character set, verified against live ObjectScale 4.4/4.3 arrays — letters, digits, whitespace, and ``. @ ! ? = "`` only; anything else (including a hyphen) is rejected client-side.
   * - ``is_enabled``
     - Whether the target is enabled. When false, the target does not send or back up notifications. (bool)

Notes
=====

- Roles. Create, update and delete require the ``SYSTEM_ADMIN`` or ``NAMESPACE_ADMIN`` role. A 403 from the cluster fails with ``Insufficient permissions`` and names the roles required for webhook target write operations.
- ``name`` validation (1-63 alphanumeric characters), ``pre_backoff_retries``/``backoff_retries`` range checks, and the ``comment`` length/character-set checks all run before any API call.
- Security. ``auth_token`` and ``ca_certificate`` are marked ``no_log``, are never included in the module's return value, and are never logged at any verbosity level. The returned ``notification_target`` dict replaces them with ``auth_token_set``/``ca_certificate_set`` booleans.
- Check mode and diff mode are fully supported (see RETURN below); check mode never sends a mutating request, and diff mode shows real before/after values for comparable fields and the fixed ``(not comparable)``/``(provided)`` notation for the two blind fields.
- Version compatibility. Supports ObjectScale 4.4 and 4.3, and Ansible 2.18 and 2.17 (n and n-1 for both, per ``meta/runtime.yml``'s ``requires_ansible: ">=2.16.0"``). The ``/rest/v1/object-webhook-targets`` API is unchanged between ObjectScale 4.3 and 4.4; no version-specific behavior exists in this module.
- ``auth_token_set``/``ca_certificate_set`` reflect whether the field was supplied in *this* task run, not whether it is actually configured on the cluster. Verified against live ObjectScale 4.4 and 4.3 arrays — neither the create/update response nor a follow-up ``GET`` ever indicates whether ``auth_token``/``ca_certificate`` are set, even immediately after setting them. A later run that does not supply the field, or a ``notification_target_info`` lookup, cannot determine the true server-side state and reports ``false`` regardless of what is actually configured.

Examples
========

.. code-block:: yaml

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

   - name: Delete a webhook notification target
     dellemc.objectscale.notification_target:
       objectscale_host: "{{ objectscale_host }}"
       objectscale_username: "{{ objectscale_username }}"
       objectscale_password: "{{ objectscale_password }}"
       validate_certs: false
       name: pagerdutyalerts
       namespace: production
       state: absent

   - name: Preview a change without applying it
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

Return Values
=============

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Key
     - Description
   * - ``changed``
     - Whether the webhook notification target was created, updated or deleted. (bool)
   * - ``notification_target``
     - The target state after the operation: ``id``, ``name``, ``url``, ``comment``, ``is_enabled``, ``status``, ``pre_backoff_retries``, ``backoff_retries``, ``auth_token_set``, ``ca_certificate_set``. (dict)
   * - ``diff``
     - Before/after state, present when diff mode is enabled and ``changed=true``. (dict)
   * - ``audit``
     - Structured audit record of the create/update/delete attempt: ``operation``, ``target_name``, ``namespace``, ``outcome``. (dict)
