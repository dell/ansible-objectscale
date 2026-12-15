.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
.. Created with antsibull-docs 2.24.0

dellemc.objectscale.security_config_info module -- Get security settings from Dell ObjectScale
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `dellemc.objectscale collection <https://galaxy.ansible.com/ui/repo/published/dellemc/objectscale/>`_ (version 1.1.0).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install dellemc.objectscale`.
You need further requirements to be able to use this module,
see `Requirements <ansible_collections.dellemc.objectscale.security_config_info_module_requirements_>`_ for details.

To use it in a playbook, specify: ``dellemc.objectscale.security_config_info``.

New in dellemc.objectscale 1.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Reads the ObjectScale security settings through the :literal:`/config\-admin/security` REST API.
- Returns all 18 settings grouped by category, with native types (booleans, integers and strings).
- The module only reads; it never changes the cluster and always reports :literal:`changed=false`.



.. _ansible_collections.dellemc.objectscale.security_config_info_module_requirements:

Requirements
------------
The below requirements are needed on the host that executes this module.

- python \>= 3.12






Parameters
----------

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th><p>Parameter</p></th>
    <th><p>Comments</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-objectscale_host"></div>
      <p style="display: inline;"><strong>objectscale_host</strong></p>
      <a class="ansibleOptionLink" href="#parameter-objectscale_host" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>IP address or FQDN of the ObjectScale management endpoint.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-objectscale_password"></div>
      <p style="display: inline;"><strong>objectscale_password</strong></p>
      <a class="ansibleOptionLink" href="#parameter-objectscale_password" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>Password for authenticating with the ObjectScale management endpoint.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-objectscale_port"></div>
      <p style="display: inline;"><strong>objectscale_port</strong></p>
      <a class="ansibleOptionLink" href="#parameter-objectscale_port" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Port number for the ObjectScale management endpoint.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">4443</code></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-objectscale_username"></div>
      <p style="display: inline;"><strong>objectscale_username</strong></p>
      <a class="ansibleOptionLink" href="#parameter-objectscale_username" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>Username for authenticating with the ObjectScale management endpoint.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-timeout"></div>
      <p style="display: inline;"><strong>timeout</strong></p>
      <a class="ansibleOptionLink" href="#parameter-timeout" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Timeout in seconds for HTTP requests to ObjectScale.</p>
      <p style="margin-top: 8px;"><b style="color: blue;">Default:</b> <code style="color: blue;">30</code></p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-validate_certs"></div>
      <p style="display: inline;"><strong>validate_certs</strong></p>
      <a class="ansibleOptionLink" href="#parameter-validate_certs" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Boolean value to enable or disable SSL certificate verification.</p>
      <p>Set to <code class='docutils literal notranslate'>false</code> when certificates are not trusted.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code style="color: blue;"><b>true</b></code> <span style="color: blue;">← (default)</span></p></li>
      </ul>

    </td>
  </tr>
  </tbody>
  </table>




Attributes
----------

.. list-table::
  :widths: auto
  :header-rows: 1

  * - Attribute
    - Support
    - Description

  * - .. _ansible_collections.dellemc.objectscale.security_config_info_module__attribute-check_mode:

      **check_mode**

    - Support: full



    -
      Can run in :literal:`check\_mode` and return changed status prediction without modifying target.



  * - .. _ansible_collections.dellemc.objectscale.security_config_info_module__attribute-diff_mode:

      **diff_mode**

    - Support: none



    -
      This module does not return diff information (read\-only info module).




Notes
-----

- Roles. This module only reads. The API reference lists reading as unrestricted, but in testing on ObjectScale 4.3 and 4.4 a System Monitor, and a user with only the Namespace Administrator role, were rejected with HTTP 500 and the message :literal:`Insufficient permissions`. Use a System Administrator or Security Administrator account. Changing the settings with \ `dellemc.objectscale.security\_config <security_config.rst>`__ needs the System Administrator or Security Administrator role for password rules and account lockout, and the System Administrator role for session settings and the user agreement, according to the ObjectScale 4.4 Administration Guide (Tables 95\-97); the API did not apply that split in testing. Portal UI check on 4.4 with all three users showed the portal UI also does not enforce the split; all users could change settings with no blocking or error messages.
- :literal:`session\_max\_life\_time\_minutes` and :literal:`password\_max\_total\_char\_count` are available through the API only; neither is shown in the ObjectScale Portal or listed in the Admin Guide.
- :emphasis:`timeout` limits the login and each request, in seconds (default 30, minimum 1). The login is retried up to three times, so an unreachable cluster can take about four times :emphasis:`timeout` before the task reports :literal:`Failed to connect`.
- ObjectScale can take a second or two to report a change, so a query that runs right after an update may still show the earlier values.
- Troubleshooting. If the cluster cannot be reached the task fails with :literal:`Failed to connect to ObjectScale at host:port` and the reason; check the host, the port (default 4443), the firewall and :emphasis:`validate\_certs`. Wrong or expired credentials fail with :literal:`Authentication failed for user`, and an untrusted certificate with a message about trusting the cluster's CA certificate. A role the cluster rejects with :literal:`Insufficient permissions` fails with that reason and a reminder that the System Administrator or Security Administrator role is required. If the cluster rejects the request the task fails with :literal:`Failed to read the security settings` followed by the message returned by the cluster.
- This module requires the ObjectScale Python client library.
- The client library is included as part of the collection.
- All operations are performed using the ObjectScale REST API.
- SSL certificate verification can be disabled for testing environments.

See Also
--------

* `dellemc.objectscale.security\_config <security_config.rst>`__

  Change the same security settings.

Examples
--------

.. code-block:: yaml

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




Return Values
-------------
The following are the fields unique to this module:

.. raw:: html

  <table style="width: 100%;">
  <thead>
    <tr>
    <th colspan="2"><p>Key</p></th>
    <th><p>Description</p></th>
  </tr>
  </thead>
  <tbody>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-changed"></div>
      <p style="display: inline;"><strong>changed</strong></p>
      <a class="ansibleOptionLink" href="#return-changed" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Always <code class='docutils literal notranslate'>false</code>; the module does not change anything.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-security_config"></div>
      <p style="display: inline;"><strong>security_config</strong></p>
      <a class="ansibleOptionLink" href="#return-security_config" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The security settings, normalized to native types and grouped by category.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> on success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-security_config/account_lockout"></div>
      <p style="display: inline;"><strong>account_lockout</strong></p>
      <a class="ansibleOptionLink" href="#return-security_config/account_lockout" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Account lockout settings.</p>
      <p>Keys are <code class='docutils literal notranslate'>user_max_login_attempts</code> and <code class='docutils literal notranslate'>user_inactive_lock_days</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-security_config/password_policy"></div>
      <p style="display: inline;"><strong>password_policy</strong></p>
      <a class="ansibleOptionLink" href="#return-security_config/password_policy" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Password rule settings.</p>
      <p>Keys are <code class='docutils literal notranslate'>password_rules_enabled</code>, <code class='docutils literal notranslate'>password_min_total_char_count</code>, <code class='docutils literal notranslate'>password_max_total_char_count</code>, <code class='docutils literal notranslate'>password_min_uppercase_char_count</code>, <code class='docutils literal notranslate'>password_min_lowercase_char_count</code>, <code class='docutils literal notranslate'>password_min_numeric_char_count</code>, <code class='docutils literal notranslate'>password_min_special_char_count</code>, <code class='docutils literal notranslate'>password_min_char_change</code>, <code class='docutils literal notranslate'>password_expiry_days</code>, <code class='docutils literal notranslate'>password_min_life_time_hours</code> and <code class='docutils literal notranslate'>password_history_count</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-security_config/session_management"></div>
      <p style="display: inline;"><strong>session_management</strong></p>
      <a class="ansibleOptionLink" href="#return-security_config/session_management" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Session settings.</p>
      <p>Keys are <code class='docutils literal notranslate'>session_max_active_count_per_user</code>, <code class='docutils literal notranslate'>session_max_life_time_minutes</code>, <code class='docutils literal notranslate'>session_max_idle_time_minutes</code> and <code class='docutils literal notranslate'>session_max_ui_idle_time_minutes</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-security_config/user_agreement"></div>
      <p style="display: inline;"><strong>user_agreement</strong></p>
      <a class="ansibleOptionLink" href="#return-security_config/user_agreement" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>User agreement banner.</p>
      <p>The only key is <code class='docutils literal notranslate'>user_agreement_text</code>.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-timing"></div>
      <p style="display: inline;"><strong>timing</strong></p>
      <a class="ansibleOptionLink" href="#return-timing" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>Durations in seconds of the steps of this task, rounded to 2 decimals. It holds no settings values or credentials.</p>
      <p><code class='docutils literal notranslate'>login_seconds</code> is the time to log in and set up the client. <code class='docutils literal notranslate'>get_seconds</code> is the first read of the settings.</p>
      <p><code class='docutils literal notranslate'>module_seconds</code> is the time from the start of the module to the end of its work. It does not include the start-up of the Python process or the logout that runs when the process exits.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> on success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-timing/get_seconds"></div>
      <p style="display: inline;"><strong>get_seconds</strong></p>
      <a class="ansibleOptionLink" href="#return-timing/get_seconds" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">float</span>
      </p>
    </td>
    <td valign="top">
      <p>Duration of the first read of the settings.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-timing/login_seconds"></div>
      <p style="display: inline;"><strong>login_seconds</strong></p>
      <a class="ansibleOptionLink" href="#return-timing/login_seconds" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">float</span>
      </p>
    </td>
    <td valign="top">
      <p>Time to log in and set up the client.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-timing/module_seconds"></div>
      <p style="display: inline;"><strong>module_seconds</strong></p>
      <a class="ansibleOptionLink" href="#return-timing/module_seconds" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">float</span>
      </p>
    </td>
    <td valign="top">
      <p>Time spent in the module, from its start to the end of its work.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>

  </tbody>
  </table>




Authors
~~~~~~~

- Dell Ansible Team (@dell)
- Dell Ansible Team (@dell)


Collection links
~~~~~~~~~~~~~~~~

* `Issue Tracker <https://www.dell.com/community/Automation/bd\-p/Automation>`__
* `Repository (Sources) <https://github.com/dell/ansible\-objectscale/tree/main>`__
