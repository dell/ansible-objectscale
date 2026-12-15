# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for SecurityConfigApi."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import json
from unittest.mock import MagicMock, patch

import pytest

from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client import client as objectscale_client
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client import rest
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (
    ApiException,
    BadRequestException,
    ForbiddenException,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils import security_config_api as sca
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import SecurityConfigApi


def make_response(status=200, payload=None, raw=None):
    resp = MagicMock()
    resp.status = status
    resp.reason = 'reason'
    resp.headers = {}
    resp.data = raw if raw is not None else json.dumps(payload).encode('utf-8')
    resp.read.return_value = resp.data
    return resp


def make_client():
    config = objectscale_client.Configuration(host='https://os.example.test:4443')
    config.api_key = {'AuthToken': 'tok-123'}
    with patch.object(rest, 'RESTClientObject', MagicMock()):
        client = objectscale_client.ApiClient(config)
    client.rest_client = MagicMock()
    return client


@pytest.fixture
def api():
    return SecurityConfigApi(make_client())


def last_call(api):
    return api.api_client.rest_client.request.call_args


def test_get_unwraps_entries(api):
    api.api_client.rest_client.request.return_value = make_response(
        payload={'entries': {'passwordRulesEnabled': 'true', 'passwordMinTotalCharCount': '8'}})
    result = api.get_security_config()
    assert result == {'passwordRulesEnabled': 'true', 'passwordMinTotalCharCount': '8'}
    assert 'entries' not in result


def test_get_calls_endpoint_with_auth_token(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'entries': {}})
    api.get_security_config()
    args, kwargs = last_call(api)
    assert args == ('GET', 'https://os.example.test:4443/config-admin/security')
    assert kwargs['headers']['X-SDS-AUTH-TOKEN'] == 'tok-123'
    assert kwargs['headers']['Accept'] == 'application/json'


@pytest.mark.parametrize('payload', [{'entries': {}}, {'entries': None}, {}])
def test_get_empty_or_missing_entries_returns_empty_dict(api, payload):
    api.api_client.rest_client.request.return_value = make_response(payload=payload)
    assert api.get_security_config() == {}


@pytest.mark.parametrize('payload', [['not', 'a', 'dict'], {'entries': 'oops'}])
def test_get_unexpected_shape_raises(api, payload):
    api.api_client.rest_client.request.return_value = make_response(payload=payload)
    with pytest.raises(ValueError, match="entries"):
        api.get_security_config()


def test_get_invalid_json_raises(api):
    api.api_client.rest_client.request.return_value = make_response(raw=b'<html>not json</html>')
    with pytest.raises(ValueError, match="not valid JSON"):
        api.get_security_config()


def test_get_http_error_raises_api_exception(api):
    api.api_client.rest_client.request.return_value = make_response(status=403, payload={'code': 1}, raw=b'{"code": 1}')
    with pytest.raises(ForbiddenException):
        api.get_security_config()


def test_update_wraps_settings_in_update_entries(api):
    api.api_client.rest_client.request.return_value = make_response(raw=b'')
    settings = {'passwordMinTotalCharCount': '12', 'passwordRulesEnabled': 'true'}
    assert api.update_security_config(settings) is True
    args, kwargs = last_call(api)
    assert args == ('PUT', 'https://os.example.test:4443/config-admin/security')
    assert kwargs['body'] == {'update_entries': settings}


def test_update_sets_json_headers_and_token(api):
    api.api_client.rest_client.request.return_value = make_response(raw=b'')
    api.update_security_config({'passwordRulesEnabled': 'true'})
    headers = last_call(api)[1]['headers']
    assert headers['Content-Type'] == 'application/json'
    assert headers['Accept'] == 'application/json'
    assert headers['X-SDS-AUTH-TOKEN'] == 'tok-123'


def test_update_http_error_raises_api_exception(api):
    api.api_client.rest_client.request.return_value = make_response(
        status=400, raw=b'{"description": "Minimum number of characters in password is 8"}')
    with pytest.raises(BadRequestException) as exc:
        api.update_security_config({'passwordMinTotalCharCount': '5'})
    assert isinstance(exc.value, ApiException)
    assert 'Minimum number of characters' in str(exc.value)


ALL_FIELDS = {
    'password_rules_enabled': 'passwordRulesEnabled',
    'password_min_total_char_count': 'passwordMinTotalCharCount',
    'password_max_total_char_count': 'passwordMaxTotalCharCount',
    'password_min_uppercase_char_count': 'passwordMinUppercaseCharCount',
    'password_min_lowercase_char_count': 'passwordMinLowercaseCharCount',
    'password_min_numeric_char_count': 'passwordMinNumericCharCount',
    'password_min_special_char_count': 'passwordMinSpecialCharCount',
    'password_min_char_change': 'passwordMinCharChange',
    'password_expiry_days': 'passwordExpiryDays',
    'password_min_life_time_hours': 'passwordMinLifeTimeHours',
    'password_history_count': 'passwordHistoryCount',
    'user_max_login_attempts': 'userMaxLoginAttempts',
    'user_inactive_lock_days': 'userInactiveLockDays',
    'session_max_active_count_per_user': 'sessionMaxActiveCountPerUser',
    'session_max_life_time_minutes': 'sessionMaxLifeTimeMinutes',
    'session_max_idle_time_minutes': 'sessionMaxIdleTimeMinutes',
    'session_max_ui_idle_time_minutes': 'sessionMaxUIIdleTimeMinutes',
    'user_agreement_text': 'userAgreementText',
}


def test_field_map_has_all_18_fields():
    assert len(sca.FIELD_MAP) == 18
    assert sca.FIELD_MAP == ALL_FIELDS


@pytest.mark.parametrize('ansible_name,api_name', sorted(ALL_FIELDS.items()))
def test_name_mapping_both_directions(ansible_name, api_name):
    assert sca.to_api_name(ansible_name) == api_name
    assert sca.to_ansible_name(api_name) == ansible_name


def test_name_mapping_unknown_field_raises():
    with pytest.raises(KeyError):
        sca.to_api_name('not_a_field')
    with pytest.raises(KeyError):
        sca.to_ansible_name('notAField')


def test_convert_keys_to_api_and_back():
    params = {'password_min_total_char_count': 12, 'session_max_ui_idle_time_minutes': 20}
    api = sca.convert_keys_to_api(params)
    assert api == {'passwordMinTotalCharCount': 12, 'sessionMaxUIIdleTimeMinutes': 20}
    assert sca.convert_keys_to_ansible(api) == params


def test_convert_keys_to_ansible_ignores_unknown_api_keys():
    assert sca.convert_keys_to_ansible({'passwordExpiryDays': '60', 'somethingNew': 'x'}) == {'password_expiry_days': '60'}


@pytest.mark.parametrize('value,expected', [(True, 'true'), (False, 'false'), (8, '8'), (0, '0'), ('banner', 'banner'), ('', '')])
def test_to_api_value(value, expected):
    assert sca.to_api_value(value) == expected


@pytest.mark.parametrize('field,raw,expected', [
    ('password_rules_enabled', 'true', True),
    ('password_rules_enabled', 'false', False),
    ('password_rules_enabled', 'TRUE', True),
    ('password_min_total_char_count', '8', 8),
    ('session_max_life_time_minutes', '480', 480),
    ('user_agreement_text', '', ''),
    ('user_agreement_text', '12', '12'),
])
def test_from_api_value_uses_field_type(field, raw, expected):
    result = sca.from_api_value(field, raw)
    assert result == expected and type(result) is type(expected)


def test_from_api_value_rejects_non_numeric_int():
    with pytest.raises(ValueError):
        sca.from_api_value('password_min_total_char_count', 'abc')


def test_from_api_value_rejects_bad_bool():
    with pytest.raises(ValueError):
        sca.from_api_value('password_rules_enabled', 'maybe')


def test_field_types_are_one_bool_sixteen_int_one_str():
    counts = {}
    for t in sca.FIELD_TYPES.values():
        counts[t] = counts.get(t, 0) + 1
    assert counts == {bool: 1, int: 16, str: 1}
    assert set(sca.FIELD_TYPES) == set(ALL_FIELDS)


def test_category_map_covers_all_fields_in_four_groups():
    assert set(sca.CATEGORY_MAP) == set(ALL_FIELDS)
    groups = {}
    for field, cat in sca.CATEGORY_MAP.items():
        groups.setdefault(cat, []).append(field)
    assert {k: len(v) for k, v in groups.items()} == {
        'password_policy': 11, 'account_lockout': 2, 'session_management': 4, 'user_agreement': 1}
    assert sca.CATEGORY_MAP['session_max_life_time_minutes'] == 'session_management'
    assert sca.CATEGORY_MAP['user_inactive_lock_days'] == 'account_lockout'


def test_requests_use_the_default_timeout_of_30_seconds(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'entries': {}})
    api.get_security_config()
    api.update_security_config({'passwordHistoryCount': '6'})
    calls = api.api_client.rest_client.request.call_args_list
    assert len(calls) == 2
    assert all(c.kwargs['_request_timeout'] == 30 for c in calls)


@pytest.mark.parametrize('timeout', [1, 5, 120])
def test_requests_use_the_given_timeout(timeout):
    wrapper = SecurityConfigApi(make_client(), timeout=timeout)
    wrapper.api_client.rest_client.request.return_value = make_response(payload={'entries': {}})
    wrapper.get_security_config()
    wrapper.update_security_config({'passwordHistoryCount': '6'})
    calls = wrapper.api_client.rest_client.request.call_args_list
    assert [c.kwargs['_request_timeout'] for c in calls] == [timeout, timeout]


def test_normalize_config_converts_to_native_types_and_ansible_names():
    raw = {'passwordRulesEnabled': 'false', 'passwordMinTotalCharCount': '8',
           'sessionMaxUIIdleTimeMinutes': '15', 'userAgreementText': '', 'somethingNew': 'x'}
    assert sca.normalize_config(raw) == {
        'password_rules_enabled': False, 'password_min_total_char_count': 8,
        'session_max_ui_idle_time_minutes': 15, 'user_agreement_text': ''}


def test_normalize_config_rejects_invalid_value():
    with pytest.raises(ValueError):
        sca.normalize_config({'passwordMinTotalCharCount': 'abc'})


def test_group_by_category_always_returns_four_groups():
    grouped = sca.group_by_category({'password_min_total_char_count': 8, 'user_max_login_attempts': 3})
    assert list(grouped) == ['password_policy', 'account_lockout', 'session_management', 'user_agreement']
    assert grouped['password_policy'] == {'password_min_total_char_count': 8}
    assert grouped['account_lockout'] == {'user_max_login_attempts': 3}
    assert grouped['session_management'] == {} and grouped['user_agreement'] == {}


def test_group_by_category_full_config_partitions_all_fields():
    full = {name: None for name in ALL_FIELDS}
    grouped = sca.group_by_category(full)
    assert {k: len(v) for k, v in grouped.items()} == {
        'password_policy': 11, 'account_lockout': 2, 'session_management': 4, 'user_agreement': 1}


class FakeApiError(Exception):
    def __init__(self, body=None):
        super().__init__('HTTP error')
        self.body = body


@pytest.mark.parametrize('body,expected', [
    ('{"description": "Minimum number of characters in password is 8"}', 'Minimum number of characters in password is 8'),
    ('{"message": "bad value"}', 'bad value'),
    ('<error><code>1013</code><description>Bad request body</description>'
     '<details>passwordMinTotalCharCount is invalid</details></error>',
     'Bad request body: passwordMinTotalCharCount is invalid'),
    ('<error><description>Only a description</description></error>', 'Only a description'),
    ('plain text failure', 'plain text failure'),
    ('{"unrelated": 1}', '{"unrelated": 1}'),
    ('["a", "b"]', '["a", "b"]'),
])
def test_api_error_message_parses_json_xml_and_text(body, expected):
    assert sca.api_error_message(FakeApiError(body)) == expected


def test_api_error_message_without_body_uses_exception_text():
    assert sca.api_error_message(FakeApiError(None)) == 'HTTP error'


PARAMS = {'objectscale_host': 'h1', 'objectscale_port': 4443, 'objectscale_username': 'alice', 'objectscale_password': 'S3cret-pw!'}
PERMISSION_BODY = '{"code": 999, "description": "An unexpected error has occurred.", "details": "Insufficient permissions for user alice"}'
LOGIN_401 = ('ObjectScale login failed (HTTP 401): b\'<?xml version="1.0"?><error><code>401</code>'
             '<description>Unauthorized</description></error>\'')


def test_permission_denied_shows_reason_and_role_hint():
    message = sca.describe_error(sca.ApiException(status=500, body=PERMISSION_BODY), 'Failed to read the security settings', PARAMS)
    assert message == ('Failed to read the security settings: Insufficient permissions for user alice '
                       '(the System Administrator or Security Administrator role is required)')


def test_permission_denied_in_xml_body():
    body = '<error><description>x</description><details>Insufficient permissions for user bob</details></error>'
    message = sca.describe_error(sca.ApiException(status=500, body=body), 'Failed', PARAMS)
    assert message == 'Failed: Insufficient permissions for user bob (the System Administrator or Security Administrator role is required)'


@pytest.mark.parametrize('body', [
    '{"description": "An unexpected error has occurred.", "details": "NullPointerException at example.Service.run(Service.java:42)"}',
    '{"description": "An unexpected error has occurred."}',
    '["insufficient permissions"]',
    'insufficient permissions',
])
def test_other_server_errors_never_show_details(body):
    message = sca.describe_error(sca.ApiException(status=500, body=body), 'Failed', PARAMS)
    assert 'NullPointer' not in message and 'role is required' not in message


def test_permission_reason_is_one_printable_line_and_capped():
    nasty = 'Insufficient permissions for user x\n\x1b[31mFAKE LOG LINE\x07\r\n' + 'y' * 500
    message = sca.describe_error(sca.ApiException(status=500, body='{"details": %s}' % json.dumps(nasty)), 'Failed', PARAMS)
    reason = message.split(': ', 1)[1].split(' (the System')[0]
    assert '\n' not in message and '\r' not in message and '\x1b' not in message and '\x07' not in message
    assert len(reason) <= 200 and reason.endswith('...')


@pytest.mark.parametrize('error', [
    sca.ApiException(status=500, body=None),
    sca.ApiException(status=500, body=''),
    Exception('connection reset'),
])
def test_permission_reason_without_response_body_is_empty(error):
    assert sca.permission_reason(error) == ''


@pytest.mark.parametrize('error', [
    Exception(LOGIN_401),
    sca.ApiException(status=401, body='{"description": "Unauthorized"}'),
])
def test_authentication_failure_has_fixed_guidance_without_response_body(error):
    message = sca.describe_error(error, 'Failed to read the security settings', PARAMS)
    assert message == ('Authentication failed for user alice at h1:4443: invalid or expired credentials. '
                       'Check objectscale_username and objectscale_password, and whether the account is locked or expired.')
    assert '<?xml' not in message and 'S3cret-pw!' not in message


def test_authentication_message_is_identical_for_any_username():
    first = sca.describe_error(Exception(LOGIN_401), 'A', dict(PARAMS, objectscale_username='real'))
    second = sca.describe_error(Exception(LOGIN_401), 'A', dict(PARAMS, objectscale_username='nobody'))
    assert first.replace('real', 'U') == second.replace('nobody', 'U')


def test_certificate_failure_has_guidance_and_does_not_suggest_disabling_as_the_fix():
    error = Exception("HTTPSConnectionPool(host='h1', port=4443): Caused by SSLError(SSLCertVerificationError(1, "
                      "'[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate'))")
    message = sca.describe_error(error, 'Failed', PARAMS)
    assert message == ("Failed to connect to ObjectScale at h1:4443: the certificate could not be verified. "
                       "Trust the cluster's CA certificate, or set validate_certs=false in test environments only.")


def test_connection_failure_keeps_endpoint_and_reason():
    assert sca.describe_error(OSError('Connection refused'), 'Failed', PARAMS) == \
        'Failed to connect to ObjectScale at h1:4443: Connection refused'


def test_pinned_wording_of_the_shared_login_helper():
    import inspect
    from ansible_collections.dellemc.objectscale.plugins.module_utils import utils
    assert 'ObjectScale login failed (HTTP {login_resp.status})' in inspect.getsource(utils.get_objectscale_connection)


def test_timing_is_empty_before_any_call(api):
    assert api.timing() == {}


def test_timing_of_a_read_has_only_get_seconds(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'entries': {}})
    api.get_security_config()
    assert set(api.timing()) == {'get_seconds'}


def test_timing_of_an_update_has_put_and_readback(api):
    api.api_client.rest_client.request.side_effect = [
        make_response(payload={'entries': {}}), make_response(raw=b''), make_response(payload={'entries': {}})]
    api.get_security_config()
    api.update_security_config({'passwordRulesEnabled': 'true'})
    api.get_security_config()
    timing = api.timing()
    assert set(timing) == {'get_seconds', 'put_seconds', 'readback_get_seconds'}
    assert all(isinstance(seconds, float) and seconds >= 0 for seconds in timing.values())


def test_timing_uses_the_first_read_and_the_last_read(api):
    api.call_seconds = [('GET', 0.5), ('PUT', 0.3), ('GET', 0.2), ('GET', 0.25)]
    assert api.timing() == {'get_seconds': 0.5, 'put_seconds': 0.3, 'readback_get_seconds': 0.25}


def test_timing_has_no_readback_without_an_update(api):
    api.call_seconds = [('GET', 0.5), ('GET', 0.4)]
    assert api.timing() == {'get_seconds': 0.5}


def test_failed_call_is_still_timed(api):
    api.api_client.rest_client.request.return_value = make_response(status=500, raw=b'{"description": "boom"}')
    with pytest.raises(ApiException):
        api.get_security_config()
    assert [verb for verb, _seconds in api.call_seconds] == ['GET']


def test_build_timing_adds_login_and_module_seconds():
    fake_api = MagicMock()
    fake_api.timing.return_value = {'get_seconds': 0.5}
    with pytest.MonkeyPatch.context() as patch_env:
        patch_env.setattr(sca, 'monotonic', lambda: 12.5)
        result = sca.build_timing(fake_api, 0.834, 10.0)
    assert result == {'login_seconds': 0.83, 'get_seconds': 0.5, 'module_seconds': 2.5}
