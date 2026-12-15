.. Created with antsibull-docs 2.24.0

dellemc.objectscale.iam_policy_info module -- Gather IAM policy information from Dell ObjectScale
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

This module is part of the `dellemc.objectscale collection <https://galaxy.ansible.com/ui/repo/published/dellemc/objectscale/>`_ (version 1.0.0).

It is not included in ``ansible-core``.
To check whether it is installed, run ``ansible-galaxy collection list``.

To install it, use: :code:`ansible\-galaxy collection install dellemc.objectscale`.
You need further requirements to be able to use this module,
see `Requirements <ansible_collections.dellemc.objectscale.iam_policy_info_module_requirements_>`_ for details.

To use it in a playbook, specify: ``dellemc.objectscale.iam_policy_info``.

New in dellemc.objectscale 1.0.0

.. contents::
   :local:
   :depth: 1


Synopsis
--------

- Gather information about IAM managed policies on Dell ObjectScale.
- Can retrieve a single policy by ARN or name, or list all policies in a namespace.
- Supports optional enrichment with policy versions and the default policy document.



.. _ansible_collections.dellemc.objectscale.iam_policy_info_module_requirements:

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
      <div class="ansibleOptionAnchor" id="parameter-include_policy_document"></div>
      <p style="display: inline;"><strong>include_policy_document</strong></p>
      <a class="ansibleOptionLink" href="#parameter-include_policy_document" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether to include the default version policy document for each policy.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>false</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-include_versions"></div>
      <p style="display: inline;"><strong>include_versions</strong></p>
      <a class="ansibleOptionLink" href="#parameter-include_versions" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether to include the list of policy versions for each policy.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>false</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-namespace_name"></div>
      <p style="display: inline;"><strong>namespace_name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-namespace_name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
        / <span style="color: red;">required</span>
      </p>
    </td>
    <td valign="top">
      <p>The ObjectScale namespace to query IAM policies from.</p>
    </td>
  </tr>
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
      <div class="ansibleOptionAnchor" id="parameter-only_attached"></div>
      <p style="display: inline;"><strong>only_attached</strong></p>
      <a class="ansibleOptionLink" href="#parameter-only_attached" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>A flag to filter the results to only the attached policies.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code style="color: blue;"><b>false</b></code> <span style="color: blue;">← (default)</span></p></li>
        <li><p><code>true</code></p></li>
      </ul>

    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-policy_arn"></div>
      <p style="display: inline;"><strong>policy_arn</strong></p>
      <a class="ansibleOptionLink" href="#parameter-policy_arn" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The Amazon Resource Name (ARN) of the IAM policy to retrieve.</p>
      <p>Takes precedence over <em>policy_name</em> for identifying a specific policy.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-policy_name"></div>
      <p style="display: inline;"><strong>policy_name</strong></p>
      <a class="ansibleOptionLink" href="#parameter-policy_name" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The friendly name of the IAM policy to retrieve.</p>
      <p>Used to construct the policy ARN if <em>policy_arn</em> is not provided.</p>
    </td>
  </tr>
  <tr>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="parameter-policy_scope"></div>
      <p style="display: inline;"><strong>policy_scope</strong></p>
      <a class="ansibleOptionLink" href="#parameter-policy_scope" title="Permalink to this option"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The scope to use for filtering the results when listing all policies.</p>
      <p>One of <code class='docutils literal notranslate'>All</code>, <code class='docutils literal notranslate'>ECS</code>, <code class='docutils literal notranslate'>AWS</code>, <code class='docutils literal notranslate'>Local</code>.</p>
      <p style="margin-top: 8px;"><b">Choices:</b></p>
      <ul>
        <li><p><code>&#34;All&#34;</code></p></li>
        <li><p><code>&#34;ECS&#34;</code></p></li>
        <li><p><code>&#34;AWS&#34;</code></p></li>
        <li><p><code>&#34;Local&#34;</code></p></li>
      </ul>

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




Notes
-----

- The :emphasis:`check\_mode` is supported. This is a read\-only info module.
- The objectscale\_client Python package must be installed. Generate it with :literal:`make build\_client` and install with :literal:`make install\_client`.
- This module requires the ObjectScale Python client library.
- The client library is included as part of the collection.
- All operations are performed using the ObjectScale REST API.
- SSL certificate verification can be disabled for testing environments.


Examples
--------

.. code-block:: yaml

    - name: List all IAM policies in a namespace
      dellemc.objectscale.iam_policy_info:
        objectscale_host: "{{ objectscale_host }}"
        objectscale_username: "{{ objectscale_username }}"
        objectscale_password: "{{ objectscale_password }}"
        validate_certs: false
        namespace_name: "mynamespace"
      register: all_policies

    - name: Get a specific IAM policy by ARN
      dellemc.objectscale.iam_policy_info:
        objectscale_host: "{{ objectscale_host }}"
        objectscale_username: "{{ objectscale_username }}"
        objectscale_password: "{{ objectscale_password }}"
        validate_certs: false
        namespace_name: "mynamespace"
        policy_arn: "urn:ecs:iam::mynamespace:policy/S3ReadOnlyPolicy"
      register: policy_info

    - name: Get a specific IAM policy by name with document and versions
      dellemc.objectscale.iam_policy_info:
        objectscale_host: "{{ objectscale_host }}"
        objectscale_username: "{{ objectscale_username }}"
        objectscale_password: "{{ objectscale_password }}"
        validate_certs: false
        namespace_name: "mynamespace"
        policy_name: "S3ReadOnlyPolicy"
        include_policy_document: true
        include_versions: true
      register: enriched_policy

    - name: List only attached policies in a namespace
      dellemc.objectscale.iam_policy_info:
        objectscale_host: "{{ objectscale_host }}"
        objectscale_username: "{{ objectscale_username }}"
        objectscale_password: "{{ objectscale_password }}"
        validate_certs: false
        namespace_name: "mynamespace"
        only_attached: true
      register: attached_policies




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
      <p>Whether or not the resource has changed. Always false for info modules.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
      <p style="margin-top: 8px; color: blue; word-wrap: break-word; word-break: break-all;"><b style="color: black;">Sample:</b> <code>false</code></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies"></div>
      <p style="display: inline;"><strong>iam_policies</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>List of IAM policy dictionaries.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> always</p>
      <p style="margin-top: 8px; color: blue; word-wrap: break-word; word-break: break-all;"><b style="color: black;">Sample:</b> <code>[{&#34;Arn&#34;: &#34;urn:ecs:iam::ns1:policy/S3ReadOnlyPolicy&#34;, &#34;AttachmentCount&#34;: 2, &#34;CreateDate&#34;: &#34;2025-01-15T10:30:00Z&#34;, &#34;DefaultVersionId&#34;: &#34;v1&#34;, &#34;Description&#34;: &#34;Grants read-only access to S3 buckets&#34;, &#34;IsAttachable&#34;: true, &#34;Path&#34;: &#34;/&#34;, &#34;PolicyId&#34;: &#34;ANPA1234567890&#34;, &#34;PolicyName&#34;: &#34;S3ReadOnlyPolicy&#34;, &#34;UpdateDate&#34;: &#34;2025-01-15T10:30:00Z&#34;}]</code></p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/Arn"></div>
      <p style="display: inline;"><strong>Arn</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/Arn" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The Amazon Resource Name (ARN) of the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/AttachmentCount"></div>
      <p style="display: inline;"><strong>AttachmentCount</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/AttachmentCount" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">integer</span>
      </p>
    </td>
    <td valign="top">
      <p>The number of entities the policy is attached to.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/CreateDate"></div>
      <p style="display: inline;"><strong>CreateDate</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/CreateDate" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The date and time the policy was created.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/DefaultVersionId"></div>
      <p style="display: inline;"><strong>DefaultVersionId</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/DefaultVersionId" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The identifier for the default version of the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/Description"></div>
      <p style="display: inline;"><strong>Description</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/Description" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The description of the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/IsAttachable"></div>
      <p style="display: inline;"><strong>IsAttachable</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/IsAttachable" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">boolean</span>
      </p>
    </td>
    <td valign="top">
      <p>Whether the policy can be attached to entities.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/Path"></div>
      <p style="display: inline;"><strong>Path</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/Path" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The path to the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/policy_document"></div>
      <p style="display: inline;"><strong>policy_document</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/policy_document" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">dictionary</span>
      </p>
    </td>
    <td valign="top">
      <p>The default version policy document (when include_policy_document is true).</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when include_policy_document is true</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/PolicyId"></div>
      <p style="display: inline;"><strong>PolicyId</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/PolicyId" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The unique identifier for the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/PolicyName"></div>
      <p style="display: inline;"><strong>PolicyName</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/PolicyName" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The friendly name of the policy.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/UpdateDate"></div>
      <p style="display: inline;"><strong>UpdateDate</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/UpdateDate" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">string</span>
      </p>
    </td>
    <td valign="top">
      <p>The date and time the policy was last updated.</p>
      <p style="margin-top: 8px;"><b>Returned:</b> success</p>
    </td>
  </tr>
  <tr>
    <td></td>
    <td valign="top">
      <div class="ansibleOptionAnchor" id="return-iam_policies/versions"></div>
      <p style="display: inline;"><strong>versions</strong></p>
      <a class="ansibleOptionLink" href="#return-iam_policies/versions" title="Permalink to this return value"></a>
      <p style="font-size: small; margin-bottom: 0;">
        <span style="color: purple;">list</span>
        / <span style="color: purple;">elements=string</span>
      </p>
    </td>
    <td valign="top">
      <p>List of policy version dicts (when include_versions is true).</p>
      <p style="margin-top: 8px;"><b>Returned:</b> when include_versions is true</p>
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
