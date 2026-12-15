.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
.. Created with antsibull-docs 2.24.0

dellemc.objectscale.security_config module -- Configure security settings on Dell ObjectScale
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `dellemc.objectscale collection <https://galaxy.ansible.com/ui/repo/published/dellemc/objectscale/>`_ (version 1.1.0).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install dellemc.objectscale`.
You need further requirements to be able to use this module,
see `Requirements <ansible_collections.dellemc.objectscale.security_config_module_requirements_>`_ for details.

To use it in a playbook, specify: ``dellemc.objectscale.security_config``.

New in dellemc.objectscale 1.1.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Updates the ObjectScale security settings through the :literal:`/config\-admin/security` REST API.
- Covers password rules, account lockout, session management and the user agreement banner.
- Only the settings that are specified are compared with the current state, and only those that differ are sent; all other settings are left unchanged.
- The module is idempotent. When every specified value already matches, nothing is sent and :literal:`changed` is :literal:`false`.
- After a successful update the module reads the settings back and returns the confirmed state.
- Every value is validated client\-side before any change is made. Valid ranges follow the ObjectScale 4.4 Administration Guide (Tables 95\-97, pp. 276\-278).
- The API is atomic; if the update is rejected, all settings keep their previous values.



.. _ansible_collections.dellemc.objectscale.security_config_module_requirements:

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
      <div class="ansibleOptionAnchor" id="parameter-password_expiry_days"></div>
      <p style="display: inline;"><strong>password_expiry_days</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_expiry_days" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Number of days after which a password expires. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordExpiryDays</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_history_count"></div>
      <p style="display: inline;"><strong>password_history_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_history_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Number of previous passwords that cannot be reused. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordHistoryCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_max_total_char_count"></div>
      <p style="display: inline;"><strong>password_max_total_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_max_total_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Maximum number of characters in a password.</p>
      <p>Must not be less than <em>password_min_total_char_count</em>.</p>
      <p>Available through the API only; not in the Admin Guide or the ObjectScale Portal.</p>
      <p>API field <code class='docutils literal notranslate'>passwordMaxTotalCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_char_change"></div>
      <p style="display: inline;"><strong>password_min_char_change</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_char_change" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of characters that must change from the previous password. Must be at least 3.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinCharChange</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_life_time_hours"></div>
      <p style="display: inline;"><strong>password_min_life_time_hours</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_life_time_hours" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of hours before a password can be changed again. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinLifeTimeHours</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_lowercase_char_count"></div>
      <p style="display: inline;"><strong>password_min_lowercase_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_lowercase_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of lowercase characters in a password. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinLowercaseCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_numeric_char_count"></div>
      <p style="display: inline;"><strong>password_min_numeric_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_numeric_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of numeric characters in a password. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinNumericCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_special_char_count"></div>
      <p style="display: inline;"><strong>password_min_special_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_special_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of special characters in a password. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinSpecialCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_total_char_count"></div>
      <p style="display: inline;"><strong>password_min_total_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_total_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of characters in a password. Must be between 8 and 256.</p>
      <p>Must not exceed <em>password_max_total_char_count</em>.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinTotalCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_min_uppercase_char_count"></div>
      <p style="display: inline;"><strong>password_min_uppercase_char_count</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_min_uppercase_char_count" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Minimum number of uppercase characters in a password. Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordMinUppercaseCharCount</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-password_rules_enabled"></div>
      <p style="display: inline;"><strong>password_rules_enabled</strong></p>
      <a class="ansibleOptionLink" href="#parameter-password_rules_enabled" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Enable or disable enforcement of the password rules.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>passwordRulesEnabled</code>.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code>false</code></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-session_max_active_count_per_user"></div>
      <p style="display: inline;"><strong>session_max_active_count_per_user</strong></p>
      <a class="ansibleOptionLink" href="#parameter-session_max_active_count_per_user" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Maximum number of concurrent sessions per user. Must be at least 2.</p>
      <p>Admin Guide 4.4, Table 96</p>
      <p>API field <code class='docutils literal notranslate'>sessionMaxActiveCountPerUser</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-session_max_idle_time_minutes"></div>
      <p style="display: inline;"><strong>session_max_idle_time_minutes</strong></p>
      <a class="ansibleOptionLink" href="#parameter-session_max_idle_time_minutes" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Maximum idle time of a session in minutes. Must be at least 15.</p>
      <p>Admin Guide 4.4, Table 96</p>
      <p>API field <code class='docutils literal notranslate'>sessionMaxIdleTimeMinutes</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-session_max_life_time_minutes"></div>
      <p style="display: inline;"><strong>session_max_life_time_minutes</strong></p>
      <a class="ansibleOptionLink" href="#parameter-session_max_life_time_minutes" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Maximum lifetime of a session in minutes.</p>
      <p>Available through the API only; not in the Admin Guide or the ObjectScale Portal.</p>
      <p>API field <code class='docutils literal notranslate'>sessionMaxLifeTimeMinutes</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-session_max_ui_idle_time_minutes"></div>
      <p style="display: inline;"><strong>session_max_ui_idle_time_minutes</strong></p>
      <a class="ansibleOptionLink" href="#parameter-session_max_ui_idle_time_minutes" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Maximum idle time of a Portal UI session in minutes. Must be at least 10.</p>
      <p>Must not exceed <em>session_max_idle_time_minutes</em>.</p>
      <p>Admin Guide 4.4, Table 96</p>
      <p>API field <code class='docutils literal notranslate'>sessionMaxUIIdleTimeMinutes</code>.</p>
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
      <div class="ansibleOptionAnchor" id="parameter-user_agreement_text"></div>
      <p style="display: inline;"><strong>user_agreement_text</strong></p>
      <a class="ansibleOptionLink" href="#parameter-user_agreement_text" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>Text of the user agreement banner shown at login. At most 5000 characters.</p>
      <p>An empty string clears the banner.</p>
      <p>Admin Guide 4.4, Table 97</p>
      <p>API field <code class='docutils literal notranslate'>userAgreementText</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-user_inactive_lock_days"></div>
      <p style="display: inline;"><strong>user_inactive_lock_days</strong></p>
      <a class="ansibleOptionLink" href="#parameter-user_inactive_lock_days" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Number of days after which a user whose password has not been changed is locked (called Max lock day in the Admin Guide). Must be at least 1.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>userInactiveLockDays</code>.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-user_max_login_attempts"></div>
      <p style="display: inline;"><strong>user_max_login_attempts</strong></p>
      <a class="ansibleOptionLink" href="#parameter-user_max_login_attempts" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>Number of failed login attempts before an account is locked. Must be at least 3.</p>
      <p>Admin Guide 4.4, Table 95</p>
      <p>API field <code class='docutils literal notranslate'>userMaxLoginAttempts</code>.</p>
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

  * - .. _ansible_collections.dellemc.objectscale.security_config_module__attribute-check_mode:

      **check_mode**

    - Support: full


      Check mode reads the current settings, works out which values differ and reports :literal:`changed` without sending any update. Every field is compared exactly; there are no secret fields.


    -
      Can run in :literal:`check\_mode` and return changed status prediction without modifying target.



  * - .. _ansible_collections.dellemc.objectscale.security_config_module__attribute-diff_mode:

      **diff_mode**

    - Support: full


      Diff output lists only the changed fields, grouped by category (\ :literal:`password\_policy`\ , :literal:`account\_lockout`\ , :literal:`session\_management`\ , :literal:`user\_agreement`\ ), in :literal:`diff.before` and :literal:`diff.after`. Nothing needs to be hidden.


    -
      Will return details on what has changed (or possibly needs changing in :literal:`check\_mode`\ ), when in diff mode.




Notes
-----

- At least one setting must be specified.
- Roles. The ObjectScale 4.4 Administration Guide says password rule and account lockout settings (Table 95) require the System Administrator or Security Administrator role, and session settings (Table 96) and the user agreement (Table 97) require the System Administrator role. The module does not check roles itself.
- In testing on ObjectScale 4.3 and 4.4 the REST API did not apply this split. A user with only the Security Administrator role, and a user with only the System Administrator role, could each read and change every category. A System Monitor, and a user with only the Namespace Administrator role, are rejected for both reading and changing, with HTTP 500 and the message :literal:`Insufficient permissions` instead of a 403. The API reference lists these calls as having no restrictions. Portal UI check on 4.4 with all three users showed the portal UI also does not enforce the split; all users could change settings with no blocking or error messages. If your cluster returns 403 for the split, the module reports which role the changed settings need.
- :emphasis:`password\_max\_total\_char\_count` and :emphasis:`session\_max\_life\_time\_minutes` are API\-only; neither is shown in the ObjectScale Portal or listed in the Admin Guide.
- Concurrent changes by other administrators are last\-write\-wins; the API offers no locking.
- :emphasis:`timeout` limits the login and each request, in seconds (default 30, minimum 1). The login is retried up to three times, so an unreachable cluster can take about four times :emphasis:`timeout` before the task reports :literal:`Failed to connect`.
- ObjectScale can take a second or two to report an update. After sending one, the module waits up to 10 seconds for the new values to appear before returning them. A task that runs right after another change may still read the earlier values.
- On ObjectScale 4.3, turning on password rules while the administrator's own password did not meet them flagged that account as needing a password reset until the rules were turned off again. Configuration calls kept working. Use a password that meets the rules before enabling them.
- Cross\-field rules are checked against the current settings merged with the supplied values. :emphasis:`password\_min\_total\_char\_count` must not exceed :emphasis:`password\_max\_total\_char\_count`\ , and :emphasis:`session\_max\_ui\_idle\_time\_minutes` must not exceed :emphasis:`session\_max\_idle\_time\_minutes`.
- Troubleshooting. A value outside its range fails before anything is sent, for example :literal:`Validation error: password\_min\_total\_char\_count must be \>= 8 (got 5`\ ). A cross\-field violation fails with :literal:`Validation error: password\_min\_total\_char\_count (40` must not exceed password\_max\_total\_char\_count (30)). A 403 fails with a message naming the role needed for the settings being changed. A role the cluster rejects with :literal:`Insufficient permissions` fails with that reason and a reminder that the System Administrator or Security Administrator role is required. Wrong or expired credentials fail with :literal:`Authentication failed for user`, and an untrusted certificate with a message about trusting the cluster's CA certificate. If the cluster cannot be reached the task fails with :literal:`Failed to connect to ObjectScale at host:port` and the reason; check the host, the port (default 4443), the firewall and :emphasis:`validate\_certs`.
- In check mode the module still reads the current settings from the cluster, so it fails if the cluster is unreachable.
- This module requires the ObjectScale Python client library.
- The client library is included as part of the collection.
- All operations are performed using the ObjectScale REST API.
- SSL certificate verification can be disabled for testing environments.

See Also
--------

* `dellemc.objectscale.security\_config\_info <security_config_info.rst>`__

  Read the same security settings.

Examples
--------

.. code-block:: yaml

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
      <p>Whether the security settings were updated.</p>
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
      <p>After an update this is the state read back from the cluster. When nothing needed to change it is the current state. In check mode it is the state that would result from the update.</p>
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
      <p><code class='docutils literal notranslate'>put_seconds</code> is the update call. It is present only when an update was sent.</p>
      <p><code class='docutils literal notranslate'>readback_get_seconds</code> is the last read after an update, which confirms the new values. It is present only when an update was sent.</p>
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
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-timing/put_seconds"></div>
      <p style="display: inline;"><strong>put_seconds</strong></p>
      <a class="ansibleOptionLink" href="#return-timing/put_seconds" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">float</span>
      </p>
    </td>
    <td valign="top">
      <p>Duration of the update call.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when an update was sent</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-timing/readback_get_seconds"></div>
      <p style="display: inline;"><strong>readback_get_seconds</strong></p>
      <a class="ansibleOptionLink" href="#return-timing/readback_get_seconds" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">float</span>
      </p>
    </td>
    <td valign="top">
      <p>Duration of the last read after an update.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when an update was sent</p>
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
