#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing the Object-cert keystore certificate chain on Dell ObjectScale."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: vdc_certificate_chain

version_added: '1.1.0'

short_description: Manage the Object-cert keystore certificate chain on Dell ObjectScale

description:
- Manages the Object-cert keystore on an ObjectScale cluster by setting or
  replacing the private key and certificate chain via the OBS Management API
  (PUT /object-cert/keystore).
- This module operates on the ObjectCertificateService endpoint, which is
  distinct from the VDCKeystoreService endpoint used by C(vdc_certificate).
- Supports check mode and diff mode.
- Idempotent — fingerprints the desired chain against the live chain before issuing PUT.
- The C(private_key_content) parameter is marked C(no_log=true) and will never appear
  in logs, output, or diffs.

author:
- Dell Ansible Team (@dell) <ansible.team@dell.com>

options:
  objectscale_host:
    description:
    - IP address or FQDN of the ObjectScale management endpoint.
    type: str
    required: true

  objectscale_port:
    description:
    - Port number for the ObjectScale management endpoint.
    type: int
    default: 4443

  objectscale_username:
    description:
    - Username for authenticating with the ObjectScale management endpoint.
    type: str
    required: true

  objectscale_password:
    description:
    - Password for authenticating with the ObjectScale management endpoint.
    type: str
    required: true

  validate_certs:
    description:
    - Boolean value to enable or disable SSL certificate verification.
    type: bool
    default: true

  timeout:
    description:
    - Timeout in seconds for API requests.
    type: int
    default: 30

  state:
    description:
    - Desired state of the Object-cert keystore.
    type: str
    choices: ['present']
    default: present

  private_key_path:
    description:
    - Path on the control node to a PEM-encoded private key file.
    - Mutually exclusive with C(private_key_content).
    type: path
    required: false

  private_key_content:
    description:
    - PEM-encoded private key content.
    - Mutually exclusive with C(private_key_path).
    - Marked sensitive; use Ansible Vault.
    type: str
    required: false

  certificate_chain_path:
    description:
    - Path on the control node to a PEM-encoded certificate chain file
      (leaf + intermediates concatenated).
    - Mutually exclusive with C(certificate_chain_content).
    type: path
    required: false

  certificate_chain_content:
    description:
    - PEM-encoded certificate chain content.
    - Mutually exclusive with C(certificate_chain_path).
    type: str
    required: false

notes:
- Requires the C(SECURITY_ADMIN) role on the configured user.
- Operation is non-disruptive — OBS hot-reloads the chain.
- Supports check mode and diff mode.
- This module manages the Object-cert (S3/object) certificate chain. For the
  VDC management certificate, use M(dellemc.objectscale.vdc_certificate).

requirements:
- python >= 3.12
- cryptography (optional, enables richer validation and metadata)
'''

EXAMPLES = r'''
- name: Replace Object-cert certificate chain using Vault-stored content
  dellemc.objectscale.vdc_certificate_chain:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: true
    private_key_content: "{{ vault_obs_private_key }}"
    certificate_chain_content: "{{ obs_object_chain_pem }}"
    state: present
  register: rot

- name: Replace Object-cert certificate chain from on-disk PEM files
  dellemc.objectscale.vdc_certificate_chain:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    private_key_path: /etc/pki/obs/object.key
    certificate_chain_path: /etc/pki/obs/object-chain.pem
    state: present
  check_mode: true
  diff: true

- name: Idempotent run (no change if chain matches)
  dellemc.objectscale.vdc_certificate_chain:
    objectscale_host: "{{ objectscale_host }}"
    objectscale_username: "{{ objectscale_username }}"
    objectscale_password: "{{ objectscale_password }}"
    validate_certs: false
    private_key_content: "{{ vault_obs_private_key }}"
    certificate_chain_content: "{{ lookup('file', 'certs/object-chain.pem') }}"
    state: present
  register: rerun
'''

RETURN = r'''
changed:
    description: Whether the Object-cert keystore was modified.
    type: bool
    returned: always
    sample: true

vdc_certificate_chain_details:
    description: Current Object-cert keystore details after the run.
    type: dict
    returned: success
    contains:
        fingerprint:
            description: SHA-256 hex digest of the normalised chain bytes.
            type: str
            sample: "ab12cd34..."
        chain:
            description: PEM-encoded certificate chain (public).
            type: str
        leaf_subject:
            description: X.509 subject of the leaf certificate (cryptography only).
            type: str
            sample: "CN=obs.example.com"
        leaf_serial:
            description: Hex serial of the leaf certificate (cryptography only).
            type: str
        not_before:
            description: ISO-8601 leaf NotBefore timestamp (cryptography only).
            type: str
        not_after:
            description: ISO-8601 leaf NotAfter timestamp (cryptography only).
            type: str
        chain_length:
            description: Count of certificates in the chain.
            type: int

diff:
    description: Before/after metadata (private key NEVER included).
    type: dict
    returned: when diff mode enabled and changed is true
'''

from ansible.module_utils.basic import AnsibleModule  # noqa: E402
# utils stays importable here: tests patch <module>.utils.get_objectscale_connection.
from ansible_collections.dellemc.objectscale.plugins.module_utils import utils  # noqa: E402, F401  # pylint: disable=unused-import
from ansible_collections.dellemc.objectscale.plugins.module_utils.utils import (  # noqa: E402
    HAS_OBJECTSCALE_CLIENT,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.vdc_keystore_api import (  # noqa: E402
    ObjectCertKeystoreApi,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.vdc_cert_common import (  # noqa: E402, E501
    ensure_client_stub_compatibility,
    run_certificate_module,
)

# Keep module-level alias so existing tests that import
# ``_ensure_client_stub_compatibility`` from this module
# continue to work.
_ensure_client_stub_compatibility = ensure_client_stub_compatibility

_LABEL = "Object-cert"
_DETAILS_KEY = "vdc_certificate_chain_details"


def main():
    _ensure_client_stub_compatibility()
    run_certificate_module(
        AnsibleModule, HAS_OBJECTSCALE_CLIENT, ObjectCertKeystoreApi,
        _LABEL, _DETAILS_KEY,
    )


if __name__ == '__main__':  # pragma: no cover
    main()
