# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from unittest.mock import MagicMock, patch
import pytest

MODULE = 'ansible_collections.dellemc.objectscale.plugins.modules.authn_provider'

PROVIDER_ID = 'urn:AuthProvider:11111111-2222-3333-4444-555555555555'

BASE_PARAMS = dict(
    objectscale_host='10.0.0.1',
    objectscale_port=4443,
    objectscale_username='admin',
    objectscale_password='secret',
    validate_certs=False,
    timeout=30,
    name='corp-ldap',
    description='Corporate LDAP',
    mode='ldap',
    server_urls=['ldaps://ldap.example.com:636'],
    domains=['example.com'],
    manager_dn='cn=admin,dc=example,dc=com',
    manager_password='bind-secret',
    search_base='dc=example,dc=com',
    search_filter='uid=%U',
    search_scope='SUBTREE',
    group_attribute='CN',
    validate_certificates=None,
    disable=None,
    group_whitelist_values=None,
    group_object_classes=None,
    group_member_attributes=None,
    state='present',
)

CURRENT = dict(
    id=PROVIDER_ID,
    name='corp-ldap',
    description='Corporate LDAP',
    mode='ldap',
    server_urls=['ldaps://ldap.example.com:636'],
    domains=['example.com'],
    manager_dn='cn=admin,dc=example,dc=com',
    search_base='dc=example,dc=com',
    search_filter='uid=%U',
    search_scope='SUBTREE',
    group_attribute='CN',
    group_whitelist_values=[],
    group_object_classes=[],
    group_member_attributes=[],
    disable=False,
    max_page_size=0,
    tags=[],
)


class ExitJson(Exception):
    """Raised by the fake exit_json so module flow stops like the real AnsibleModule."""


def _resp(data):
    resp = MagicMock()
    resp.to_dict.return_value = data
    return resp


def make_obj(params=None, existing=None, check_mode=False, diff=False):
    from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider

    module_mock = MagicMock()
    module_mock.params = dict(BASE_PARAMS, **(params or {}))
    module_mock.check_mode = check_mode
    module_mock._diff = diff
    module_mock.exit_json.side_effect = ExitJson

    with patch(f'{MODULE}.AnsibleModule', return_value=module_mock), \
         patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', True), \
         patch(f'{MODULE}.utils.get_objectscale_connection', return_value=MagicMock()), \
         patch(f'{MODULE}.AuthProviderApi'):
        obj = AuthnProvider()

    obj.module = module_mock
    api = MagicMock()
    if existing is None:
        api.auth_provider_service_list_providers.return_value = _resp({'authnprovider': []})
    else:
        api.auth_provider_service_list_providers.return_value = _resp(
            {'authnprovider': [{'id': existing['id'], 'name': existing['name'], 'link': None}]})
        api.auth_provider_service_get_provider.return_value = _resp(dict(existing))
    api.auth_provider_service_create_provider.return_value = _resp(dict(CURRENT))
    api.auth_provider_service_update_provider.return_value = _resp(dict(CURRENT))
    obj.authn_api = api
    return obj


def run(obj):
    with pytest.raises(ExitJson):
        obj.perform_module_operation()
    return obj.module.exit_json.call_args[1]


def request_body(request):
    """Return a request as a plain dict: a model when the vendored client imports, a dict when it does not."""
    return request.to_dict() if hasattr(request, 'to_dict') else dict(request)


def sent_create_body(obj):
    kwargs = obj.authn_api.auth_provider_service_create_provider.call_args[1]
    return request_body(kwargs['auth_provider_service_create_provider_request'])


class TestArgumentSpec:
    def test_parameters_and_types(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        spec = AuthnProvider.get_authn_provider_parameters()
        expected = {
            'name': 'str', 'description': 'str', 'mode': 'str', 'state': 'str',
            'server_urls': 'list', 'domains': 'list', 'manager_dn': 'str',
            'manager_password': 'str', 'search_base': 'str', 'search_filter': 'str',
            'search_scope': 'str', 'group_attribute': 'str',
            'validate_certificates': 'bool', 'disable': 'bool',
            'group_whitelist_values': 'list', 'group_object_classes': 'list',
            'group_member_attributes': 'list',
        }
        assert {k: v['type'] for k, v in spec.items()} == expected
        assert spec['name']['required'] is True
        assert spec['mode']['choices'] == ['ldap', 'ad']
        assert spec['state']['choices'] == ['present', 'absent']
        assert spec['state']['default'] == 'present'
        assert spec['server_urls']['elements'] == 'str'
        assert spec['domains']['elements'] == 'str'
        for field in ('group_whitelist_values', 'group_object_classes', 'group_member_attributes'):
            assert spec[field]['elements'] == 'str'

    def test_manager_password_is_no_log(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        spec = AuthnProvider.get_authn_provider_parameters()
        assert spec['manager_password']['no_log'] is True
        assert not any(v.get('no_log') for k, v in spec.items() if k != 'manager_password')

    def test_connection_parameters_included(self):
        obj = make_obj()
        for key in ('objectscale_host', 'objectscale_port', 'objectscale_username',
                    'objectscale_password', 'validate_certs', 'timeout'):
            assert key in obj.module_params


class TestCreate:
    def test_create_ldap_provider(self):
        obj = make_obj()
        result = run(obj)
        body = sent_create_body(obj)
        assert result['changed'] is True
        assert body == {
            'name': 'corp-ldap',
            'description': 'Corporate LDAP',
            'mode': 'ldap',
            'server_urls': ['ldaps://ldap.example.com:636'],
            'domains': ['example.com'],
            'manager_dn': 'cn=admin,dc=example,dc=com',
            'manager_password': 'bind-secret',
            'search_base': 'dc=example,dc=com',
            'search_filter': 'uid=%U',
            'search_scope': 'SUBTREE',
            'group_attribute': 'CN',
            'validate_certificates': True,
            'disable': False,
        }
        assert result['authn_provider_details']['id'] == PROVIDER_ID

    def test_create_defaults_disable_to_false(self):
        # ObjectScale rejects a create without 'disable' ("Required parameter disable was missing").
        obj = make_obj(params=dict(disable=None))
        run(obj)
        assert sent_create_body(obj)['disable'] is False

    def test_create_ad_provider_with_domains(self):
        obj = make_obj(params=dict(
            name='corp-ad', mode='ad', server_urls=['ldaps://ad.corp.com:636'],
            domains=['corp.com', 'emea.corp.com'], group_attribute='memberOf'))
        result = run(obj)
        body = sent_create_body(obj)
        assert result['changed'] is True
        assert body['mode'] == 'ad'
        assert body['domains'] == ['corp.com', 'emea.corp.com']
        assert body['group_attribute'] == 'memberOf'

    def test_create_ad_provider_with_group_settings(self):
        obj = make_obj(params=dict(
            name='corp-ad', mode='ad', group_attribute='memberOf',
            group_object_classes=['group'], group_member_attributes=['member'],
            group_whitelist_values=['*Admin*', '*Storage*']))
        run(obj)
        body = sent_create_body(obj)
        assert body['group_attribute'] == 'memberOf'
        assert body['group_object_classes'] == ['group']
        assert body['group_member_attributes'] == ['member']
        assert body['group_whitelist_values'] == ['*Admin*', '*Storage*']

    def test_create_omits_unset_group_lists(self):
        obj = make_obj()
        run(obj)
        body = sent_create_body(obj)
        for field in ('group_whitelist_values', 'group_object_classes', 'group_member_attributes'):
            assert field not in body

    def test_create_passes_disable(self):
        obj = make_obj(params=dict(disable=True))
        run(obj)
        assert sent_create_body(obj)['disable'] is True

    def test_create_does_not_look_up_by_id_when_absent(self):
        obj = make_obj()
        run(obj)
        obj.authn_api.auth_provider_service_get_provider.assert_not_called()

    @pytest.mark.parametrize('field', [
        'mode', 'description', 'server_urls', 'domains', 'manager_dn', 'manager_password',
        'search_base', 'search_filter', 'search_scope', 'group_attribute',
    ])
    def test_missing_required_field_fails_before_api_call(self, field):
        obj = make_obj(params={field: None})
        result = run(obj)
        assert result['failed'] is True
        assert field in result['msg']
        obj.authn_api.auth_provider_service_create_provider.assert_not_called()

    def test_empty_list_counts_as_missing(self):
        obj = make_obj(params=dict(server_urls=[]))
        result = run(obj)
        assert result['failed'] is True
        assert 'server_urls' in result['msg']
        obj.authn_api.auth_provider_service_create_provider.assert_not_called()

    def test_all_missing_fields_reported_together(self):
        obj = make_obj(params=dict(domains=None, search_filter=None))
        result = run(obj)
        assert 'domains' in result['msg'] and 'search_filter' in result['msg']

    def test_create_api_error_fails_with_message(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.side_effect = Exception('boom')
        result = run(obj)
        assert result['failed'] is True
        assert 'corp-ldap' in result['msg'] and 'boom' in result['msg']


class TestSecureDefaults:
    def test_validate_certificates_defaults_to_true_on_create(self):
        obj = make_obj(params=dict(validate_certificates=None))
        run(obj)
        assert sent_create_body(obj)['validate_certificates'] is True

    def test_validate_certificates_false_is_honoured(self):
        obj = make_obj(params=dict(validate_certificates=False))
        run(obj)
        assert sent_create_body(obj)['validate_certificates'] is False

    def test_manager_password_never_in_result(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.return_value = _resp(
            dict(CURRENT, manager_password='bind-secret'))
        result = run(obj)
        assert 'bind-secret' not in repr(result)
        assert 'manager_password' not in result['authn_provider_details']

    def test_manager_password_not_in_error_message(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.side_effect = Exception('bad request')
        result = run(obj)
        assert 'bind-secret' not in result['msg']


def sent_update(obj):
    kwargs = obj.authn_api.auth_provider_service_update_provider.call_args[1]
    return kwargs['id'], request_body(kwargs['auth_provider_service_update_provider_request'])


# Update/delete tests only pass the fields under test, mirroring a real playbook for an
# existing provider; every other module parameter is None.
UPDATE_NONE = {k: None for k in (
    'description', 'mode', 'server_urls', 'domains', 'manager_dn', 'manager_password',
    'search_base', 'search_filter', 'search_scope', 'group_attribute',
    'validate_certificates', 'disable', 'group_whitelist_values', 'group_object_classes',
    'group_member_attributes')}


DISABLED = dict(CURRENT, disable=True)


def make_existing(**params):
    """Existing, enabled provider (ObjectScale re-validates it on every update)."""
    return make_obj(params=dict(UPDATE_NONE, **params), existing=CURRENT)


def make_disabled(**params):
    """Existing, disabled provider (partial updates are accepted)."""
    return make_obj(params=dict(UPDATE_NONE, **params), existing=DISABLED)


class TestLookup:
    def test_finds_provider_by_name_among_several(self):
        obj = make_existing()
        obj.authn_api.auth_provider_service_list_providers.return_value = _resp({'authnprovider': [
            {'id': 'urn:AuthProvider:other', 'name': 'other', 'link': None},
            {'id': PROVIDER_ID, 'name': 'corp-ldap', 'link': None},
        ]})
        result = run(obj)
        obj.authn_api.auth_provider_service_get_provider.assert_called_once_with(id=PROVIDER_ID, _request_timeout=30)
        assert result['authn_provider_details']['id'] == PROVIDER_ID

    def test_list_error_fails(self):
        obj = make_existing()
        obj.authn_api.auth_provider_service_list_providers.side_effect = Exception('list boom')
        result = run(obj)
        assert result['failed'] is True
        assert 'corp-ldap' in result['msg'] and 'list boom' in result['msg']


class TestUpdate:
    def test_no_changes_makes_no_put(self):
        obj = make_existing(search_base=CURRENT['search_base'], description=CURRENT['description'],
                            server_urls=list(CURRENT['server_urls']), domains=list(CURRENT['domains']))
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False
        assert result['authn_provider_details']['id'] == PROVIDER_ID

    def test_name_only_is_noop_and_needs_no_create_fields(self):
        obj = make_existing()
        result = run(obj)
        assert result.get('failed') is None
        assert result['changed'] is False
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_scalar_change_sends_only_changed_field(self):
        obj = make_disabled(search_base='ou=users,dc=example,dc=com', search_filter=CURRENT['search_filter'])
        result = run(obj)
        provider_id, body = sent_update(obj)
        assert provider_id == PROVIDER_ID
        assert body == {'search_base': 'ou=users,dc=example,dc=com'}
        assert result['changed'] is True

    def test_multiple_scalar_changes(self):
        obj = make_existing(description='New description', manager_dn='cn=svc,dc=example,dc=com',
                            search_scope='ONELEVEL', disable=True)
        run(obj)
        assert sent_update(obj)[1] == {
            'description': 'New description', 'manager_dn': 'cn=svc,dc=example,dc=com',
            'search_scope': 'ONELEVEL', 'disable': True,
        }

    def test_manager_password_always_sent_and_changed(self):
        obj = make_disabled(manager_password='new-bind-secret')
        result = run(obj)
        assert sent_update(obj)[1] == {'manager_password': 'new-bind-secret'}
        assert result['changed'] is True
        assert 'new-bind-secret' not in repr(result)

    def test_validate_certificates_always_sent_when_specified(self):
        obj = make_disabled(validate_certificates=True)
        result = run(obj)
        assert sent_update(obj)[1] == {'validate_certificates': True}
        assert result['changed'] is True

    def test_server_urls_converge_with_add_and_remove(self):
        obj = make_disabled(server_urls=['ldaps://ldap2.example.com:636'])
        run(obj)
        assert sent_update(obj)[1] == {'server_url_changes': {
            'add': ['ldaps://ldap2.example.com:636'], 'remove': ['ldaps://ldap.example.com:636']}}

    def test_domains_add_only(self):
        obj = make_disabled(domains=['example.com', 'emea.example.com'])
        run(obj)
        assert sent_update(obj)[1] == {'domain_changes': {'add': ['emea.example.com']}}

    def test_domains_remove_only(self):
        obj = make_obj(params=dict(UPDATE_NONE, domains=['example.com']),
                       existing=dict(DISABLED, domains=['example.com', 'old.example.com']))
        run(obj)
        assert sent_update(obj)[1] == {'domain_changes': {'remove': ['old.example.com']}}

    def test_list_order_does_not_matter(self):
        obj = make_obj(params=dict(UPDATE_NONE, domains=['b.com', 'a.com']),
                       existing=dict(CURRENT, domains=['a.com', 'b.com']))
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False

    def test_duplicate_desired_values_are_not_added_twice(self):
        obj = make_disabled(domains=['example.com', 'new.com', 'new.com'])
        run(obj)
        assert sent_update(obj)[1] == {'domain_changes': {'add': ['new.com']}}

    def test_mode_not_sent_on_update(self):
        obj = make_existing(mode='ad')
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False

    def test_changed_mode_on_existing_provider_warns(self):
        obj = make_existing(mode='ad')
        run(obj)
        obj.module.warn.assert_called_once()
        assert 'mode' in obj.module.warn.call_args[0][0] and 'corp-ldap' in obj.module.warn.call_args[0][0]

    def test_unchanged_mode_does_not_warn(self):
        obj = make_existing(mode='ldap')
        run(obj)
        obj.module.warn.assert_not_called()

    def test_details_come_from_update_response(self):
        obj = make_disabled(search_base='ou=new,dc=example,dc=com')
        obj.authn_api.auth_provider_service_update_provider.return_value = _resp(
            dict(CURRENT, search_base='ou=new,dc=example,dc=com', manager_password='leak'))
        result = run(obj)
        assert result['authn_provider_details']['search_base'] == 'ou=new,dc=example,dc=com'
        assert 'manager_password' not in result['authn_provider_details']

    def test_update_api_error_fails(self):
        obj = make_disabled(search_base='ou=new,dc=example,dc=com')
        obj.authn_api.auth_provider_service_update_provider.side_effect = Exception('put boom')
        result = run(obj)
        assert result['failed'] is True
        assert 'corp-ldap' in result['msg'] and 'put boom' in result['msg']


GROUP_FIELDS = [
    ('group_whitelist_values', 'group_whitelist_value_changes'),
    ('group_object_classes', 'group_object_class_changes'),
    ('group_member_attributes', 'group_member_attribute_changes'),
]


@pytest.mark.parametrize('field,changes_key', GROUP_FIELDS)
class TestGroupListConvergence:
    def test_add_and_remove(self, field, changes_key):
        obj = make_obj(params=dict(UPDATE_NONE, **{field: ['keep', 'new']}),
                       existing=dict(DISABLED, **{field: ['keep', 'old']}))
        result = run(obj)
        assert sent_update(obj)[1] == {changes_key: {'add': ['new'], 'remove': ['old']}}
        assert result['changed'] is True

    def test_no_change_sends_nothing(self, field, changes_key):
        obj = make_obj(params=dict(UPDATE_NONE, **{field: ['b', 'a']}),
                       existing=dict(DISABLED, **{field: ['a', 'b']}))
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False

    def test_clear_all(self, field, changes_key):
        obj = make_obj(params=dict(UPDATE_NONE, **{field: []}),
                       existing=dict(DISABLED, **{field: ['a', 'b']}))
        run(obj)
        assert sent_update(obj)[1] == {changes_key: {'remove': ['a', 'b']}}

    def test_add_to_empty(self, field, changes_key):
        obj = make_obj(params=dict(UPDATE_NONE, **{field: ['a', 'b']}),
                       existing=dict(DISABLED, **{field: []}))
        run(obj)
        assert sent_update(obj)[1] == {changes_key: {'add': ['a', 'b']}}

    def test_unset_parameter_leaves_list_alone(self, field, changes_key):
        obj = make_obj(params=dict(UPDATE_NONE), existing=dict(DISABLED, **{field: ['a']}))
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False


class TestGroupListConvergenceEnabled:
    def test_enabled_provider_change_carries_bind_context(self):
        obj = make_existing(group_whitelist_values=['*Admin*'], manager_password='bind-secret')
        run(obj)
        assert sent_update(obj)[1] == {
            'group_whitelist_value_changes': {'add': ['*Admin*']}, 'manager_password': 'bind-secret',
            'mode': 'ldap', 'manager_dn': CURRENT['manager_dn'], 'search_base': CURRENT['search_base'],
            'group_attribute': CURRENT['group_attribute'],
        }

    def test_all_three_lists_in_one_update(self):
        obj = make_disabled(group_whitelist_values=['*Admin*'], group_object_classes=['group'],
                            group_member_attributes=['member'])
        run(obj)
        assert sent_update(obj)[1] == {
            'group_whitelist_value_changes': {'add': ['*Admin*']},
            'group_object_class_changes': {'add': ['group']},
            'group_member_attribute_changes': {'add': ['member']},
        }


class TestEnabledUpdateCarriesGroupAttribute:
    """ObjectScale re-validates an enabled provider on every update; for AD it rejects the PUT
    ("The group attribute null could not be found in AD schema") unless group_attribute is sent.
    The module sends the provider's current, stored value, never the declared one."""

    AD_CURRENT = dict(CURRENT, mode='ad', group_attribute='memberOf', domains=['corp.com'])

    def test_enabled_ad_description_update_sends_stored_group_attribute(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='New description', manager_password='bind-secret'),
                       existing=self.AD_CURRENT)
        run(obj)
        assert sent_update(obj)[1]['group_attribute'] == 'memberOf'

    @pytest.mark.parametrize('field', ['group_whitelist_values', 'group_object_classes', 'group_member_attributes'])
    def test_enabled_group_list_update_sends_stored_group_attribute(self, field):
        obj = make_obj(params=dict(UPDATE_NONE, manager_password='bind-secret', **{field: ['new']}),
                       existing=self.AD_CURRENT)
        run(obj)
        assert sent_update(obj)[1]['group_attribute'] == 'memberOf'

    def test_enabled_ldap_update_sends_stored_group_attribute(self):
        obj = make_existing(description='New description', manager_password='bind-secret')
        run(obj)
        assert sent_update(obj)[1]['group_attribute'] == CURRENT['group_attribute']

    def test_stored_value_is_sent_not_the_declared_case_variant(self):
        obj = make_obj(params=dict(UPDATE_NONE, group_attribute='MEMBEROF', description='New description',
                                   manager_password='bind-secret'), existing=self.AD_CURRENT)
        run(obj)
        assert sent_update(obj)[1]['group_attribute'] == 'memberOf'

    def test_disabled_provider_update_does_not_send_group_attribute(self):
        obj = make_disabled(description='New description')
        run(obj)
        assert 'group_attribute' not in sent_update(obj)[1]

    def test_provider_becoming_enabled_sends_stored_group_attribute(self):
        obj = make_obj(params=dict(UPDATE_NONE, disable=False, manager_password='bind-secret'),
                       existing=dict(self.AD_CURRENT, disable=True))
        run(obj)
        assert sent_update(obj)[1]['group_attribute'] == 'memberOf'

    def test_unchanged_enabled_provider_sends_nothing(self):
        obj = make_obj(params=dict(UPDATE_NONE, description=CURRENT['description']), existing=self.AD_CURRENT)
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False

    def test_diff_does_not_show_group_attribute_as_changed(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='New description', manager_password='bind-secret'),
                       existing=self.AD_CURRENT, diff=True)
        diff = run(obj)['diff']
        assert diff['after']['group_attribute'] == diff['before']['group_attribute'] == 'memberOf'


class ApiError(Exception):
    """Mimics the generated client's ApiException: HTTP status plus a JSON body."""

    def __init__(self, status, body):
        super().__init__('(%s) Reason: Bad Request' % status)
        self.status = status
        self.body = body


CONNECTIVITY_BODY = (
    '{"code": 1008, "description": "Invalid parameter", "details": "The authentication provider '
    'could not be added or modified because of the following error: Connection to LDAP server '
    '[ldap://ldap.example.com] failed. Please, check the scheme, accessibility of the LDAP server '
    'and port. LDAP error: ldap.example.com:389; nested exception is '
    'javax.naming.CommunicationException: connect timed out."}'
)


class TestConnectivity:
    def test_create_sends_disable_false_so_objectscale_tests_connectivity(self):
        obj = make_obj()
        run(obj)
        assert sent_create_body(obj)['disable'] is False

    def test_create_connectivity_failure_is_actionable(self):
        obj = make_obj(params=dict(server_urls=['ldap://ldap.example.com']))
        obj.authn_api.auth_provider_service_create_provider.side_effect = ApiError(400, CONNECTIVITY_BODY)
        result = run(obj)
        assert result['failed'] is True
        msg = result['msg']
        assert msg.startswith('Creating authentication provider corp-ldap failed with error: Invalid parameter: ')
        assert 'Connection to LDAP server [ldap://ldap.example.com] failed' in msg
        assert 'connect timed out' in msg
        assert "Check that ObjectScale can reach server_urls ['ldap://ldap.example.com']" in msg
        assert 'disable=true' in msg

    def test_update_connectivity_failure_uses_current_server_urls(self):
        obj = make_existing(description='New description', manager_password='bind-secret')
        obj.authn_api.auth_provider_service_update_provider.side_effect = ApiError(400, CONNECTIVITY_BODY)
        result = run(obj)
        assert result['msg'].startswith('Modifying authentication provider corp-ldap failed with error: ')
        assert "server_urls %s" % CURRENT['server_urls'] in result['msg']

    def test_update_connectivity_failure_uses_declared_server_urls(self):
        obj = make_existing(server_urls=['ldap://new.example.com'], manager_password='bind-secret')
        obj.authn_api.auth_provider_service_update_provider.side_effect = ApiError(400, CONNECTIVITY_BODY)
        result = run(obj)
        assert "server_urls ['ldap://new.example.com']" in result['msg']

    def test_other_errors_show_details_without_connectivity_hint(self):
        body = ('{"code": 1008, "description": "Invalid parameter", '
                '"details": "Domain example.com already exists in another authentication provider"}')
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.side_effect = ApiError(400, body)
        result = run(obj)
        assert result['msg'] == ('Creating authentication provider corp-ldap failed with error: Invalid parameter: '
                                 'Domain example.com already exists in another authentication provider')

    def test_non_json_body_falls_back(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.side_effect = ApiError(500, 'gateway timeout')
        result = run(obj)
        assert result['msg'] == 'Creating authentication provider corp-ldap failed with error: gateway timeout'

    def test_disabled_create_skips_connectivity(self):
        obj = make_obj(params=dict(disable=True))
        result = run(obj)
        assert result['changed'] is True
        assert sent_create_body(obj)['disable'] is True


GROUP_ATTRIBUTE_MSG = ("group_attribute cannot be changed on an existing authentication provider. "
                       "To use a different group_attribute, delete and recreate the provider.")


class TestGroupAttributeImmutable:
    def test_changed_group_attribute_fails_without_put(self):
        obj = make_disabled(group_attribute='memberOf')
        result = run(obj)
        assert result['failed'] is True
        assert result['msg'] == GROUP_ATTRIBUTE_MSG
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_rejected_even_with_other_changes(self):
        obj = make_disabled(group_attribute='memberOf', description='New description',
                            domains=['example.com', 'new.com'])
        result = run(obj)
        assert result['msg'] == GROUP_ATTRIBUTE_MSG
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_rejected_before_manager_password_check(self):
        obj = make_existing(group_attribute='memberOf', description='New description')
        result = run(obj)
        assert result['msg'] == GROUP_ATTRIBUTE_MSG

    def test_case_only_difference_is_not_a_change(self):
        # ObjectScale treats group_attribute case-insensitively (CN -> cn is accepted without the override).
        obj = make_existing(group_attribute='cn')
        result = run(obj)
        assert result.get('failed') is None and result['changed'] is False
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_case_only_difference_with_other_changes_sends_no_group_attribute(self):
        obj = make_disabled(group_attribute='cn', description='New description')
        run(obj)
        assert sent_update(obj)[1] == {'description': 'New description'}

    def test_not_checked_on_create(self):
        obj = make_obj(params=dict(group_attribute='memberOf'))
        result = run(obj)
        assert result['changed'] is True
        assert sent_create_body(obj)['group_attribute'] == 'memberOf'

    def test_not_checked_on_delete(self):
        obj = make_existing(state='absent', group_attribute='memberOf')
        result = run(obj)
        assert result['changed'] is True
        obj.authn_api.auth_provider_service_delete_provider.assert_called_once_with(id=PROVIDER_ID, _request_timeout=30)


class TestGroupAttributeUnchanged:
    def test_unchanged_group_attribute_raises_no_error_and_other_fields_update(self):
        obj = make_disabled(group_attribute=CURRENT['group_attribute'], description='New description')
        result = run(obj)
        assert result.get('failed') is None
        assert result['changed'] is True
        assert sent_update(obj)[1] == {'description': 'New description'}

    def test_unchanged_group_attribute_alone_is_noop(self):
        obj = make_existing(group_attribute=CURRENT['group_attribute'])
        result = run(obj)
        assert result.get('failed') is None and result['changed'] is False
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()


class TestUpdateEnabledProvider:
    CONTEXT = {'mode': 'ldap', 'manager_dn': CURRENT['manager_dn'], 'search_base': CURRENT['search_base'],
               'group_attribute': CURRENT['group_attribute']}

    def test_change_without_manager_password_fails_before_api_call(self):
        obj = make_existing(description='New description')
        result = run(obj)
        assert result['failed'] is True
        assert 'manager_password' in result['msg'] and 'corp-ldap' in result['msg']
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_change_with_manager_password_adds_context_from_current(self):
        obj = make_existing(description='New description', manager_password='bind-secret')
        result = run(obj)
        assert sent_update(obj)[1] == dict(self.CONTEXT, description='New description',
                                           manager_password='bind-secret')
        assert result['changed'] is True

    def test_changed_context_fields_use_desired_values(self):
        obj = make_existing(search_base='ou=new,dc=example,dc=com',
                            manager_dn='cn=svc,dc=example,dc=com', manager_password='bind-secret')
        run(obj)
        assert sent_update(obj)[1] == {
            'mode': 'ldap', 'manager_dn': 'cn=svc,dc=example,dc=com',
            'search_base': 'ou=new,dc=example,dc=com', 'manager_password': 'bind-secret',
            'group_attribute': CURRENT['group_attribute'],
        }

    def test_list_change_gets_context(self):
        obj = make_existing(domains=['example.com', 'new.com'], manager_password='bind-secret')
        run(obj)
        assert sent_update(obj)[1] == dict(self.CONTEXT, domain_changes={'add': ['new.com']},
                                           manager_password='bind-secret')

    def test_password_only_rotation_gets_context(self):
        obj = make_existing(manager_password='rotated-secret')
        result = run(obj)
        assert sent_update(obj)[1] == dict(self.CONTEXT, manager_password='rotated-secret')
        assert result['changed'] is True

    def test_disabling_uses_minimal_put(self):
        obj = make_existing(disable=True)
        run(obj)
        assert sent_update(obj)[1] == {'disable': True}

    def test_enabling_disabled_provider_requires_manager_password(self):
        obj = make_disabled(disable=False)
        result = run(obj)
        assert result['failed'] is True and 'manager_password' in result['msg']
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()

    def test_enabling_disabled_provider_with_password_adds_context(self):
        obj = make_disabled(disable=False, manager_password='bind-secret')
        run(obj)
        assert sent_update(obj)[1] == dict(self.CONTEXT, disable=False, manager_password='bind-secret')

    def test_noop_on_enabled_provider_needs_no_password(self):
        obj = make_existing(description=CURRENT['description'])
        result = run(obj)
        assert result.get('failed') is None and result['changed'] is False
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()


class TestListChanges:
    def test_helper(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        assert AuthnProvider.list_changes(['a', 'b'], ['b', 'c']) == {'add': ['c'], 'remove': ['a']}
        assert AuthnProvider.list_changes(None, ['a']) == {'add': ['a']}
        assert AuthnProvider.list_changes(['a'], []) == {'remove': ['a']}
        assert AuthnProvider.list_changes(['a'], ['a']) is None


class TestDelete:
    def test_delete_existing_provider(self):
        obj = make_existing(state='absent')
        result = run(obj)
        obj.authn_api.auth_provider_service_delete_provider.assert_called_once_with(id=PROVIDER_ID, _request_timeout=30)
        assert result['changed'] is True
        assert result['authn_provider_details'] is None

    def test_delete_missing_provider_is_noop(self):
        obj = make_obj(params=dict(UPDATE_NONE, state='absent'))
        result = run(obj)
        obj.authn_api.auth_provider_service_delete_provider.assert_not_called()
        assert result['changed'] is False

    def test_delete_rejected_for_dependencies_surfaces_api_error(self):
        class ApiError(Exception):
            status = 400
            body = '{"code": 1008, "description": "Authentication provider is in use by management users"}'
        obj = make_existing(state='absent')
        obj.authn_api.auth_provider_service_delete_provider.side_effect = ApiError()
        result = run(obj)
        assert result['failed'] is True
        assert result['msg'] == ("Deleting authentication provider corp-ldap failed with error: "
                                 "Authentication provider is in use by management users")

    def test_delete_api_error_fails(self):
        obj = make_existing(state='absent')
        obj.authn_api.auth_provider_service_delete_provider.side_effect = Exception('del boom')
        result = run(obj)
        assert result['failed'] is True
        assert 'corp-ldap' in result['msg'] and 'del boom' in result['msg']


class TestInit:
    def _init(self, has_client=True, api_cls=MagicMock(), connect=None):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        module_mock = MagicMock()
        module_mock.params = dict(BASE_PARAMS)
        module_mock.exit_json.side_effect = ExitJson
        with patch(f'{MODULE}.AnsibleModule', return_value=module_mock), \
             patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', has_client), \
             patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=connect), \
             patch(f'{MODULE}.AuthProviderApi', api_cls):
            with pytest.raises(ExitJson):
                AuthnProvider()
        return module_mock.exit_json.call_args[1]

    def test_missing_client_package(self):
        result = self._init(has_client=False)
        assert result['failed'] is True and 'objectscale_client' in result['msg']

    def test_missing_auth_provider_api(self):
        result = self._init(api_cls=None)
        assert result['failed'] is True and 'Auth Provider API' in result['msg']

    def test_connection_failure(self):
        result = self._init(connect=Exception('login refused'))
        assert result['failed'] is True and 'login refused' in result['msg']

    def test_main_runs_module(self):
        with patch(f'{MODULE}.AuthnProvider') as cls:
            from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import main
            main()
        cls.return_value.perform_module_operation.assert_called_once_with()


def assert_no_writes(obj):
    obj.authn_api.auth_provider_service_create_provider.assert_not_called()
    obj.authn_api.auth_provider_service_update_provider.assert_not_called()
    obj.authn_api.auth_provider_service_delete_provider.assert_not_called()


class TestCheckMode:
    def test_module_declares_check_mode_support(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        with patch(f'{MODULE}.AnsibleModule') as module_cls, \
             patch(f'{MODULE}.HAS_OBJECTSCALE_CLIENT', True), \
             patch(f'{MODULE}.utils.get_objectscale_connection'), \
             patch(f'{MODULE}.AuthProviderApi'):
            AuthnProvider()
        assert module_cls.call_args[1]['supports_check_mode'] is True

    def test_create_predicts_change_without_post(self):
        obj = make_obj(check_mode=True)
        result = run(obj)
        assert result['changed'] is True
        assert result['authn_provider_details'] is None
        assert_no_writes(obj)
        obj.authn_api.auth_provider_service_list_providers.assert_called_once_with(_request_timeout=30)

    def test_create_validation_still_applies(self):
        obj = make_obj(params=dict(domains=None), check_mode=True)
        result = run(obj)
        assert result['failed'] is True and 'domains' in result['msg']
        assert_no_writes(obj)

    def test_update_predicts_change_without_put(self):
        obj = make_obj(params=dict(UPDATE_NONE, search_base='ou=new,dc=example,dc=com',
                                   group_whitelist_values=['*Admin*']),
                       existing=DISABLED, check_mode=True)
        result = run(obj)
        assert result['changed'] is True
        assert result['authn_provider_details']['search_base'] == CURRENT['search_base']
        assert_no_writes(obj)
        obj.authn_api.auth_provider_service_get_provider.assert_called_once_with(id=PROVIDER_ID, _request_timeout=30)

    def test_update_group_attribute_change_predicts_failure(self):
        obj = make_obj(params=dict(UPDATE_NONE, group_attribute='memberOf'), existing=CURRENT, check_mode=True)
        result = run(obj)
        assert result['failed'] is True and result['msg'] == GROUP_ATTRIBUTE_MSG
        assert_no_writes(obj)

    def test_update_enabled_without_password_predicts_failure(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='New description'), existing=CURRENT, check_mode=True)
        result = run(obj)
        assert result['failed'] is True and 'manager_password' in result['msg']
        assert_no_writes(obj)

    def test_delete_predicts_change_without_delete(self):
        obj = make_obj(params=dict(UPDATE_NONE, state='absent'), existing=CURRENT, check_mode=True)
        result = run(obj)
        assert result['changed'] is True
        assert result['authn_provider_details'] is None
        assert_no_writes(obj)

    def test_delete_missing_provider_predicts_no_change(self):
        obj = make_obj(params=dict(UPDATE_NONE, state='absent'), check_mode=True)
        assert run(obj)['changed'] is False
        assert_no_writes(obj)

    def test_no_changes_predicts_no_change(self):
        obj = make_obj(params=dict(UPDATE_NONE, description=CURRENT['description']), existing=CURRENT,
                       check_mode=True)
        result = run(obj)
        assert result['changed'] is False
        assert_no_writes(obj)


class TestNoOpDetection:
    """AC-018/AC-019: the current provider is read first and nothing is sent when nothing differs."""

    FULL = dict(
        description=CURRENT['description'], server_urls=list(CURRENT['server_urls']),
        domains=list(CURRENT['domains']), manager_dn=CURRENT['manager_dn'],
        search_base=CURRENT['search_base'], search_filter=CURRENT['search_filter'],
        search_scope=CURRENT['search_scope'], group_attribute=CURRENT['group_attribute'],
        group_whitelist_values=[], group_object_classes=[], group_member_attributes=[], disable=False,
    )

    def test_every_field_matching_makes_no_put(self):
        obj = make_existing(**self.FULL)
        result = run(obj)
        obj.authn_api.auth_provider_service_get_provider.assert_called_once_with(id=PROVIDER_ID, _request_timeout=30)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False

    def test_matching_arrays_in_any_order_make_no_put(self):
        existing = dict(CURRENT, group_whitelist_values=['*A*', '*B*'], domains=['a.com', 'b.com'])
        obj = make_obj(params=dict(UPDATE_NONE, group_whitelist_values=['*B*', '*A*'], domains=['b.com', 'a.com']),
                       existing=existing)
        result = run(obj)
        obj.authn_api.auth_provider_service_update_provider.assert_not_called()
        assert result['changed'] is False


class TestApiGeneratedFields:
    """AC-020: id and creation_time are returned but never sent."""

    def test_id_and_creation_time_returned_after_create(self):
        obj = make_obj()
        obj.authn_api.auth_provider_service_create_provider.return_value = _resp(
            dict(CURRENT, creation_time=1730000000000))
        details = run(obj)['authn_provider_details']
        assert details['id'] == PROVIDER_ID
        assert details['creation_time'] == 1730000000000

    def test_creation_time_key_present_as_none_when_api_omits_it(self):
        # ObjectScale 4.4 returns creation_time: null, which the client drops.
        obj = make_existing()
        details = run(obj)['authn_provider_details']
        assert 'creation_time' in details and details['creation_time'] is None
        assert details['id'] == PROVIDER_ID

    def test_creation_time_key_present_after_update(self):
        obj = make_disabled(description='New description')
        assert 'creation_time' in run(obj)['authn_provider_details']

    def test_not_sent_on_create(self):
        obj = make_obj()
        run(obj)
        body = sent_create_body(obj)
        assert 'id' not in body and 'creation_time' not in body

    def test_not_sent_on_update_even_when_current_state_has_them(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='New description', manager_password='bind-secret'),
                       existing=dict(CURRENT, creation_time=1730000000000))
        run(obj)
        body = sent_update(obj)[1]
        assert 'id' not in body and 'creation_time' not in body

    def test_not_module_parameters(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        spec = AuthnProvider.get_authn_provider_parameters()
        assert 'id' not in spec and 'creation_time' not in spec


PUBLIC_CURRENT = dict(CURRENT, creation_time=None)


class TestDiffMode:
    def test_create_diff(self):
        obj = make_obj(params=dict(group_whitelist_values=['*Admin*']), diff=True)
        diff = run(obj)['diff']
        assert diff['before'] == {}
        after = diff['after']
        assert after['name'] == 'corp-ldap' and after['mode'] == 'ldap'
        assert after['server_urls'] == BASE_PARAMS['server_urls']
        assert after['group_whitelist_values'] == ['*Admin*']
        assert after['validate_certificates'] is True and after['disable'] is False
        assert after['manager_password'] == '<REDACTED>'
        assert 'bind-secret' not in repr(diff)

    def test_update_diff_shows_before_and_after(self):
        obj = make_obj(params=dict(UPDATE_NONE, search_base='ou=new,dc=example,dc=com',
                                   domains=['example.com', 'new.com'], group_whitelist_values=['*Admin*']),
                       existing=DISABLED, diff=True)
        diff = run(obj)['diff']
        assert diff['before'] == dict(PUBLIC_CURRENT, disable=True)
        assert diff['after'] == dict(PUBLIC_CURRENT, disable=True, search_base='ou=new,dc=example,dc=com',
                                     domains=['example.com', 'new.com'], group_whitelist_values=['*Admin*'])

    def test_update_diff_redacts_password_after_and_omits_it_before(self):
        obj = make_existing(manager_password='new-secret', description='New description')
        obj.module._diff = True
        diff = run(obj)['diff']
        assert diff['after']['manager_password'] == '<REDACTED>'
        assert diff['after']['description'] == 'New description'
        assert 'manager_password' not in diff['before']
        assert 'new-secret' not in repr(diff)

    def test_update_diff_includes_validate_certificates_when_sent(self):
        obj = make_obj(params=dict(UPDATE_NONE, validate_certificates=False), existing=DISABLED, diff=True)
        diff = run(obj)['diff']
        assert 'validate_certificates' not in diff['before']
        assert diff['after']['validate_certificates'] is False

    def test_update_diff_lists_have_no_duplicates(self):
        obj = make_obj(params=dict(UPDATE_NONE, domains=['example.com', 'new.com', 'new.com']),
                       existing=DISABLED, diff=True)
        result = run(obj)
        assert sent_update(obj)[1] == {'domain_changes': {'add': ['new.com']}}
        assert result['diff']['after']['domains'] == ['example.com', 'new.com']

    def test_delete_diff(self):
        obj = make_obj(params=dict(UPDATE_NONE, state='absent'), existing=CURRENT, diff=True)
        diff = run(obj)['diff']
        assert diff == {'before': PUBLIC_CURRENT, 'after': {}}

    def test_no_diff_when_nothing_changed(self):
        obj = make_obj(params=dict(UPDATE_NONE, description=CURRENT['description']), existing=CURRENT, diff=True)
        result = run(obj)
        assert result['changed'] is False and 'diff' not in result

    def test_no_diff_for_missing_provider_delete(self):
        obj = make_obj(params=dict(UPDATE_NONE, state='absent'), diff=True)
        assert 'diff' not in run(obj)

    def test_no_diff_without_diff_mode(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='x'), existing=DISABLED)
        result = run(obj)
        assert result['changed'] is True and 'diff' not in result


class TestCheckModeDiffConsistency:
    """AC-017: check mode predicts the same change and diff as a real run."""

    CASES = {
        'create': dict(params=dict(group_object_classes=['groupOfNames'])),
        'update': dict(params=dict(UPDATE_NONE, search_base='ou=new,dc=example,dc=com',
                                   group_member_attributes=['member']), existing=DISABLED),
        'update_enabled': dict(params=dict(UPDATE_NONE, domains=['new.com'], manager_password='bind-secret'),
                               existing=CURRENT),
        'delete': dict(params=dict(UPDATE_NONE, state='absent'), existing=CURRENT),
        'noop': dict(params=dict(UPDATE_NONE, description=CURRENT['description']), existing=CURRENT),
    }

    @pytest.mark.parametrize('case', sorted(CASES))
    def test_check_mode_matches_real_run(self, case):
        real = run(make_obj(diff=True, **self.CASES[case]))
        predicted = run(make_obj(diff=True, check_mode=True, **self.CASES[case]))
        assert predicted['changed'] == real['changed']
        assert predicted.get('diff') == real.get('diff')


PERMISSION_BODY = ('{"code": 999, "description": "An unexpected error has occurred.", '
                   '"details": "Insufficient permissions for user monitor1.", "retryable": false}')


class TestSearchScopeValidation:
    """AC-021: invalid values are rejected by AnsibleModule before any API call."""

    def test_choices(self):
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        assert AuthnProvider.get_authn_provider_parameters()['search_scope']['choices'] == ['ONELEVEL', 'SUBTREE']

    def test_invalid_value_rejected_with_er_text(self):
        # AnsibleModule validates the argument spec with ArgumentSpecValidator before the module
        # code (and so any API call) runs.
        from ansible.module_utils.common.arg_spec import ArgumentSpecValidator
        from ansible_collections.dellemc.objectscale.plugins.module_utils import utils
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        spec = utils.get_objectscale_management_host_parameters()
        spec.update(AuthnProvider.get_authn_provider_parameters())
        params = {k: v for k, v in dict(BASE_PARAMS, search_scope='INVALID').items() if v is not None}
        result = ArgumentSpecValidator(spec).validate(params)
        messages = ' '.join(result.error_messages)
        assert 'search_scope must be one of: ONELEVEL, SUBTREE' in messages
        params['search_scope'] = 'SUBTREE'
        assert ArgumentSpecValidator(spec).validate(params).error_messages == []

    def test_lowercase_value_rejected(self):
        # ObjectScale itself rejects 'subtree' ("Invalid value subtree for parameter search_scope").
        from ansible.module_utils.common.arg_spec import ArgumentSpecValidator
        from ansible_collections.dellemc.objectscale.plugins.modules.authn_provider import AuthnProvider
        spec = AuthnProvider.get_authn_provider_parameters()
        result = ArgumentSpecValidator(spec).validate(dict(name='x', search_scope='subtree'))
        assert result.error_messages


class TestPermissionErrors:
    """AC-022: ObjectScale reports missing roles as HTTP 500 'Insufficient permissions ...'."""

    @pytest.mark.parametrize('setup', ['create', 'update', 'delete'])
    def test_write_permission_error_is_translated(self, setup):
        error = ApiError(500, PERMISSION_BODY)
        if setup == 'create':
            obj = make_obj()
            obj.authn_api.auth_provider_service_create_provider.side_effect = error
        elif setup == 'update':
            obj = make_disabled(description='New description')
            obj.authn_api.auth_provider_service_update_provider.side_effect = error
        else:
            obj = make_existing(state='absent')
            obj.authn_api.auth_provider_service_delete_provider.side_effect = error
        msg = run(obj)['msg']
        assert 'Operation requires SECURITY_ADMIN role. API error: ' in msg
        assert 'Insufficient permissions for user monitor1.' in msg


class TestRequestTimeout:
    """AC-023: the module timeout applies to every API call."""

    def test_timeout_passed_to_every_call(self):
        obj = make_obj(params=dict(UPDATE_NONE, description='New description', timeout=12), existing=DISABLED)
        run(obj)
        api = obj.authn_api
        for call in (api.auth_provider_service_list_providers, api.auth_provider_service_get_provider,
                     api.auth_provider_service_update_provider):
            assert call.call_args[1]['_request_timeout'] == 12

    def test_timeout_on_create_and_delete(self):
        obj = make_obj(params=dict(timeout=7))
        run(obj)
        assert obj.authn_api.auth_provider_service_create_provider.call_args[1]['_request_timeout'] == 7
        obj = make_obj(params=dict(UPDATE_NONE, state='absent', timeout=7), existing=CURRENT)
        run(obj)
        assert obj.authn_api.auth_provider_service_delete_provider.call_args[1]['_request_timeout'] == 7
