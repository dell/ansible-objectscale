# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from ansible_collections.dellemc.objectscale.plugins.module_utils.authn_provider_utils import (
    WRITE_ROLES, READ_ROLES, api_error_message,
)


class ApiError(Exception):
    def __init__(self, status, body):
        super().__init__('(%s) Reason: error' % status)
        self.status = status
        self.body = body


GENERIC = 'An unexpected error has occurred.'
PERMISSION_BODY = ('{"code": 999, "description": "%s", '
                   '"details": "Insufficient permissions for user monitor1.", "retryable": false}' % GENERIC)
CONNECTIVITY_BODY = ('{"code": 1008, "description": "Invalid parameter", "details": "Connection to LDAP '
                     'server [ldap://ldap.example.com] failed. connect timed out."}')


def test_description_and_details():
    body = '{"description": "Invalid parameter", "details": "Domain a.com already exists"}'
    assert api_error_message(ApiError(400, body)) == 'Invalid parameter: Domain a.com already exists'


def test_description_only():
    assert api_error_message(ApiError(400, '{"description": "Invalid parameter"}')) == 'Invalid parameter'


def test_non_json_body_and_no_body_fall_back():
    assert api_error_message(ApiError(502, 'bad gateway')) == 'bad gateway'
    assert api_error_message(Exception('connection refused')) == 'connection refused'


def test_connectivity_hint_needs_server_urls():
    msg = api_error_message(ApiError(400, CONNECTIVITY_BODY), server_urls=['ldap://ldap.example.com'])
    assert "Check that ObjectScale can reach server_urls ['ldap://ldap.example.com']" in msg
    assert 'Check that' not in api_error_message(ApiError(400, CONNECTIVITY_BODY))


def test_insufficient_permissions_is_translated_and_keeps_raw_error():
    msg = api_error_message(ApiError(500, PERMISSION_BODY))
    assert msg == ('Operation requires SECURITY_ADMIN role. API error: %s: '
                   'Insufficient permissions for user monitor1.' % GENERIC)


def test_read_role_hint():
    msg = api_error_message(ApiError(500, PERMISSION_BODY), required_roles=READ_ROLES)
    assert msg.startswith('Operation requires SECURITY_ADMIN, SYSTEM_ADMIN or SYSTEM_MONITOR role. API error: ')


def test_http_403_is_translated_even_without_details():
    msg = api_error_message(ApiError(403, '{"description": "Forbidden"}'))
    assert msg == 'Operation requires SECURITY_ADMIN role. API error: Forbidden'


def test_role_constants():
    assert WRITE_ROLES == 'SECURITY_ADMIN'
    assert READ_ROLES == 'SECURITY_ADMIN, SYSTEM_ADMIN or SYSTEM_MONITOR'
