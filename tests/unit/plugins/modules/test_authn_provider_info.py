# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from unittest.mock import MagicMock, patch
import pytest
from ansible_collections.dellemc.objectscale.tests.unit.plugins.modules.module_exit import ModuleExit, exits

MODULE = 'ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info'

LDAP_ID = 'urn:AuthProvider:11111111-1111-1111-1111-111111111111'
AD_ID = 'urn:AuthProvider:22222222-2222-2222-2222-222222222222'

BASE_PARAMS = dict(
    objectscale_host='10.0.0.1',
    objectscale_port=4443,
    objectscale_username='admin',
    objectscale_password='secret',
    validate_certs=False,
    timeout=30,
    name=None,
    id=None,
)

PROVIDERS = {
    LDAP_ID: dict(id=LDAP_ID, name='corp-ldap', mode='ldap', domains=['example.com'],
                  server_urls=['ldap://ldap.example.com'], disable=False, manager_password='leak'),
    AD_ID: dict(id=AD_ID, name='corp-ad', mode='ad', domains=['corp.com'],
                server_urls=['ldap://ad.corp.com'], disable=True),
}


class ExitJson(Exception):
    """Raised by the fake exit_json so module flow stops like the real AnsibleModule."""


class NotFound(Exception):
    status = 404


def _resp(data):
    resp = MagicMock()
    resp.to_dict.return_value = data
    return resp


def make_obj(params=None):
    from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import AuthnProviderInfo

    module_mock = MagicMock()
    module_mock.params = dict(BASE_PARAMS, **(params or {}))
    module_mock.exit_json.side_effect = ExitJson

    with patch(f'{MODULE}.AnsibleModule', return_value=module_mock), \
         patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', True), \
         patch(f'{MODULE}.utils.get_objectscale_connection', return_value=MagicMock()), \
         patch(f'{MODULE}.AuthProviderApi'):
        obj = AuthnProviderInfo()

    obj.module = module_mock
    api = MagicMock()
    api.auth_provider_service_list_providers.return_value = _resp({'authnprovider': [
        {'id': p['id'], 'name': p['name'], 'link': None} for p in PROVIDERS.values()]})

    def get_provider(id, _request_timeout=None):
        if id not in PROVIDERS:
            raise NotFound('not found')
        return _resp(dict(PROVIDERS[id]))
    api.auth_provider_service_get_provider.side_effect = get_provider
    obj.authn_api = api
    return obj


def run(obj):
    with pytest.raises(ExitJson):
        obj.perform_module_operation()
    return obj.module.exit_json.call_args[1]


class TestModuleSetup:
    def test_argument_spec(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import AuthnProviderInfo
        assert AuthnProviderInfo.get_authn_provider_info_parameters() == dict(
            name=dict(type='str'), id=dict(type='str'))

    def test_supports_check_mode_and_exclusive_filters(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import AuthnProviderInfo
        with patch(f'{MODULE}.AnsibleModule') as module_cls, \
             patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', True), \
             patch(f'{MODULE}.utils.get_objectscale_connection'), \
             patch(f'{MODULE}.AuthProviderApi'):
            AuthnProviderInfo()
        kwargs = module_cls.call_args[1]
        assert kwargs['supports_check_mode'] is True
        assert kwargs['mutually_exclusive'] == [('name', 'id')]
        assert 'objectscale_host' in kwargs['argument_spec']


class TestQuery:
    def test_list_all_returns_full_details_without_password(self):
        obj = make_obj()
        result = run(obj)
        assert result['changed'] is False
        assert [p['name'] for p in result['authn_providers']] == ['corp-ldap', 'corp-ad']
        assert result['authn_providers'][0]['domains'] == ['example.com']
        assert all('manager_password' not in p for p in result['authn_providers'])
        assert 'leak' not in repr(result)

    def test_list_all_empty(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_list_providers.return_value = _resp({'authnprovider': []})
        assert run(obj)['authn_providers'] == []

    def test_query_by_name(self):
        obj = make_obj(dict(name='corp-ad'))
        result = run(obj)
        assert [p['id'] for p in result['authn_providers']] == [AD_ID]
        obj.authn_api.auth_provider_service_get_provider.assert_called_once_with(id=AD_ID, _request_timeout=30)

    def test_query_by_id(self):
        obj = make_obj(dict(id=LDAP_ID))
        result = run(obj)
        assert [p['name'] for p in result['authn_providers']] == ['corp-ldap']
        assert 'manager_password' not in result['authn_providers'][0]
        obj.authn_api.auth_provider_service_list_providers.assert_not_called()

    def test_unknown_name_returns_empty_without_failing(self):
        obj = make_obj(dict(name='does-not-exist'))
        result = run(obj)
        assert result.get('failed') is None
        assert result['authn_providers'] == []

    def test_unknown_id_returns_empty_without_failing(self):
        obj = make_obj(dict(id='urn:AuthProvider:missing'))
        result = run(obj)
        assert result.get('failed') is None
        assert result['authn_providers'] == []

    def test_empty_id_fails_instead_of_listing_everything(self):
        obj = make_obj(dict(id=''))
        result = run(obj)
        assert result['failed'] is True and 'id' in result['msg']
        obj.authn_api.auth_provider_service_list_providers.assert_not_called()
        obj.authn_api.auth_provider_service_get_provider.assert_not_called()

    def test_empty_name_returns_empty(self):
        obj = make_obj(dict(name=''))
        assert run(obj)['authn_providers'] == []

    def test_check_mode_behaves_identically(self):
        obj = make_obj(dict(name='corp-ldap'))
        obj.module.check_mode = True
        result = run(obj)
        assert [p['id'] for p in result['authn_providers']] == [LDAP_ID]


class TestErrors:
    def test_list_error_fails(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_list_providers.side_effect = Exception('list boom')
        result = run(obj)
        assert result['failed'] is True and 'list boom' in result['msg']

    def test_get_error_other_than_not_found_fails(self):
        obj = make_obj(dict(id=LDAP_ID))
        obj.authn_api.auth_provider_service_get_provider.side_effect = Exception('get boom')
        result = run(obj)
        assert result['failed'] is True and LDAP_ID in result['msg'] and 'get boom' in result['msg']


class TestInit:
    def _init(self, has_client=True, api_cls=MagicMock(), connect=None):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import AuthnProviderInfo
        module_mock = MagicMock()
        module_mock.params = dict(BASE_PARAMS)
        module_mock.exit_json.side_effect = ExitJson
        with patch(f'{MODULE}.AnsibleModule', return_value=module_mock), \
             patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', has_client), \
             patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=connect), \
             patch(f'{MODULE}.AuthProviderApi', api_cls):
            with pytest.raises(ExitJson):
                AuthnProviderInfo()
        return module_mock.exit_json.call_args[1]

    def test_missing_client_package(self):
        assert 'objectscale_client' in self._init(has_client=False)['msg']

    def test_missing_auth_provider_api(self):
        assert 'Auth Provider API' in self._init(api_cls=None)['msg']

    def test_connection_failure(self):
        assert 'login refused' in self._init(connect=Exception('login refused'))['msg']

    def test_main_runs_module(self):
        with patch(f'{MODULE}.AuthnProviderInfo') as cls:
            from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import main
            main()
        cls.return_value.perform_module_operation.assert_called_once_with()


class TestDefensiveReturns:
    """exit_json ends the process, so initialisation must stop at the first failure."""

    def _init_raising(self, has_client=True, api_cls=MagicMock(), connect=None):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider_info import AuthnProviderInfo
        module_mock = exits(MagicMock())
        module_mock.params = dict(BASE_PARAMS)
        with patch(f'{MODULE}.AnsibleModule', return_value=module_mock), \
             patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', has_client), \
             patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=connect), \
             patch(f'{MODULE}.AuthProviderApi', api_cls):
            with pytest.raises(ModuleExit):
                AuthnProviderInfo()
        return module_mock

    @pytest.mark.parametrize('kwargs', [
        dict(has_client=False), dict(api_cls=None), dict(connect=Exception('down')),
    ])
    def test_init_stops_after_failure(self, kwargs):
        module_mock = self._init_raising(**kwargs)
        module_mock.exit_json.assert_called_once()
        assert module_mock.exit_json.call_args[1]['failed'] is True

    def test_get_and_list_return_empty_after_failure(self):
        obj = make_obj()
        obj.module.exit_json.side_effect = None
        obj.authn_api.auth_provider_service_get_provider.side_effect = Exception('boom')
        obj.authn_api.auth_provider_service_list_providers.side_effect = Exception('boom')
        assert obj.get_provider(LDAP_ID) is None
        assert obj.list_provider_ids() == []


class TestApiGeneratedFields:
    def test_id_and_creation_time_keys_always_present(self):
        obj = make_obj(dict(id=AD_ID))
        provider = run(obj)['authn_providers'][0]
        assert provider['id'] == AD_ID
        assert 'creation_time' in provider and provider['creation_time'] is None

    def test_creation_time_passed_through(self):
        obj = make_obj(dict(id=AD_ID))
        obj.authn_api.auth_provider_service_get_provider.side_effect = lambda id, _request_timeout=None: _resp(
            dict(PROVIDERS[AD_ID], creation_time=1730000000000))
        assert run(obj)['authn_providers'][0]['creation_time'] == 1730000000000


class InfoApiError(Exception):
    def __init__(self, status, body):
        super().__init__('(%s) Reason: error' % status)
        self.status = status
        self.body = body


class TestErrorMessagesAndTimeout:
    def test_api_details_included(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_list_providers.side_effect = InfoApiError(
            400, '{"description": "Invalid parameter", "details": "Something specific"}')
        assert run(obj)['msg'] == ('Listing authentication providers failed with error: '
                                   'Invalid parameter: Something specific')

    def test_permission_error_uses_read_roles(self):
        obj = make_obj(dict(id=LDAP_ID))
        obj.authn_api.auth_provider_service_get_provider.side_effect = InfoApiError(
            500, '{"description": "Error", "details": "Insufficient permissions for user x."}')
        assert 'Operation requires SECURITY_ADMIN, SYSTEM_ADMIN or SYSTEM_MONITOR role. API error: ' in run(obj)['msg']

    def test_timeout_passed_to_every_call(self):
        obj = make_obj(dict(timeout=9))
        run(obj)
        assert obj.authn_api.auth_provider_service_list_providers.call_args[1]['_request_timeout'] == 9
        assert all(c[1]['_request_timeout'] == 9
                   for c in obj.authn_api.auth_provider_service_get_provider.call_args_list)
