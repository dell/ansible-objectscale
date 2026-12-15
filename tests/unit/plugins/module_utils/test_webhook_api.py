# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for WebhookApi."""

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
from ansible_collections.dellemc.objectscale.plugins.module_utils import webhook_api as wa
from ansible_collections.dellemc.objectscale.plugins.module_utils.webhook_api import WebhookApi


def make_response(status=200, payload=None, raw=None):
    resp = MagicMock()
    resp.status = status
    resp.reason = 'reason'
    resp.headers = {}
    if raw is not None:
        resp.data = raw
    elif payload is not None:
        resp.data = json.dumps(payload).encode('utf-8')
    else:
        resp.data = b''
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
    return WebhookApi(make_client())


def last_call(api):
    return api.api_client.rest_client.request.call_args


class FakeApiError(Exception):
    def __init__(self, body=None):
        super().__init__('HTTP error')
        self.body = body


@pytest.mark.parametrize('body,expected', [
    ('{"description": "Name must be A-Z, a-z, 0-9"}', 'Name must be A-Z, a-z, 0-9'),
    ('{"message": "bad value"}', 'bad value'),
    ('<error><code>1013</code><description>Bad request body</description>'
     '<details>name is invalid</details></error>', 'Bad request body: name is invalid'),
    ('<error><description>Only a description</description></error>', 'Only a description'),
    ('plain text failure', 'plain text failure'),
    ('{"unrelated": 1}', '{"unrelated": 1}'),
])
def test_api_error_message_parses_json_xml_and_text(body, expected):
    assert wa.api_error_message(FakeApiError(body)) == expected


def test_api_error_message_without_body_uses_exception_text():
    assert wa.api_error_message(FakeApiError(None)) == 'HTTP error'


def test_permission_reason_without_body_is_empty():
    assert wa.permission_reason(FakeApiError(None)) == ''


def test_permission_reason_in_xml_body():
    body = '<error><description>x</description><details>Insufficient permissions for user bob</details></error>'
    assert wa.permission_reason(FakeApiError(body)) == 'Insufficient permissions for user bob'


def test_parse_json_invalid_body_raises_value_error(api):
    with pytest.raises(ValueError, match="not valid JSON"):
        api._parse_json(make_response(raw=b'<html>not json</html>'))


def test_derive_urn():
    assert wa.derive_urn('production', 'pagerdutyalerts') == 'urn:osc:webhook::production:pagerdutyalerts'


def test_derive_urn_different_namespace_and_name():
    assert wa.derive_urn('staging', 'slackbasic') == 'urn:osc:webhook::staging:slackbasic'


# --- create ---

def test_create_posts_to_webhook_targets_path(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'name': 'x'})
    api.create_webhook_target({'name': 'x', 'url': 'https://example.test'}, namespace='production')
    args, kwargs = last_call(api)
    assert args == ('POST', 'https://os.example.test:4443/rest/v1/object-webhook-targets')
    assert kwargs['body'] == {'name': 'x', 'url': 'https://example.test'}


def test_create_sends_namespace_header_and_auth_token(api):
    api.api_client.rest_client.request.return_value = make_response(payload={})
    api.create_webhook_target({'name': 'x'}, namespace='production')
    headers = last_call(api)[1]['headers']
    assert headers['x-emc-namespace'] == 'production'
    assert headers['X-SDS-AUTH-TOKEN'] == 'tok-123'
    assert headers['Content-Type'] == 'application/json'
    assert headers['Accept'] == 'application/json'


def test_create_returns_parsed_response(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'name': 'x', 'url': 'y'})
    result = api.create_webhook_target({'name': 'x'}, namespace='production')
    assert result == {'name': 'x', 'url': 'y'}


def test_create_http_error_raises_api_exception(api):
    api.api_client.rest_client.request.return_value = make_response(
        status=400, raw=b'{"description": "Name must be A-Z, a-z, 0-9"}')
    with pytest.raises(BadRequestException) as exc:
        api.create_webhook_target({'name': 'invalid-name!'}, namespace='production')
    assert isinstance(exc.value, ApiException)
    assert 'Name must be A-Z' in str(exc.value)


# --- update ---

def test_update_patches_by_urn(api):
    api.api_client.rest_client.request.return_value = make_response(payload={})
    api.update_webhook_target('urn:osc:webhook::production:pagerdutyalerts', {'url': 'https://new.test'},
                              namespace='production')
    args, kwargs = last_call(api)
    assert args[0] == 'PATCH'
    assert args[1] == ('https://os.example.test:4443/rest/v1/object-webhook-targets/'
                       'urn%3Aosc%3Awebhook%3A%3Aproduction%3Apagerdutyalerts')
    assert kwargs['body'] == {'url': 'https://new.test'}


def test_update_returns_parsed_response(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'url': 'https://new.test'})
    result = api.update_webhook_target('urn:osc:webhook::production:x', {'url': 'https://new.test'}, namespace='production')
    assert result == {'url': 'https://new.test'}


def test_update_no_content_returns_none(api):
    api.api_client.rest_client.request.return_value = make_response(status=204, raw=b'')
    assert api.update_webhook_target('urn:osc:webhook::production:x', {'url': 'y'}, namespace='production') is None


def test_update_http_error_raises_api_exception(api):
    api.api_client.rest_client.request.return_value = make_response(status=403, raw=b'{"details": "Insufficient permissions"}')
    with pytest.raises(ForbiddenException):
        api.update_webhook_target('urn:osc:webhook::production:x', {'url': 'y'}, namespace='production')


# --- delete ---

def test_delete_calls_delete_by_urn(api):
    api.api_client.rest_client.request.return_value = make_response(status=204, raw=b'')
    result = api.delete_webhook_target('urn:osc:webhook::production:pagerdutyalerts', namespace='production')
    assert result is True
    args, _kwargs = last_call(api)
    assert args[0] == 'DELETE'
    assert args[1].endswith('urn%3Aosc%3Awebhook%3A%3Aproduction%3Apagerdutyalerts')


def test_delete_http_error_raises_api_exception(api):
    api.api_client.rest_client.request.return_value = make_response(status=500, raw=b'{"description": "boom"}')
    with pytest.raises(ApiException):
        api.delete_webhook_target('urn:osc:webhook::production:x', namespace='production')


# --- get ---

def test_get_derives_urn_and_calls_get(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'name': 'pagerdutyalerts'})
    result = api.get_webhook_target('pagerdutyalerts', namespace='production')
    assert result == {'name': 'pagerdutyalerts'}
    args, _kwargs = last_call(api)
    assert args[0] == 'GET'
    assert args[1].endswith('urn%3Aosc%3Awebhook%3A%3Aproduction%3Apagerdutyalerts')


def test_get_not_found_returns_none(api):
    api.api_client.rest_client.request.return_value = make_response(status=404, raw=b'{"description": "not found"}')
    assert api.get_webhook_target('nonexistent', namespace='production') is None


def test_get_other_error_is_raised(api):
    api.api_client.rest_client.request.return_value = make_response(status=403, raw=b'{"details": "Insufficient permissions"}')
    with pytest.raises(ForbiddenException):
        api.get_webhook_target('x', namespace='production')


# --- list ---

def test_list_calls_webhook_targets_path_with_namespace(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    api.list_webhook_targets(namespace='production')
    args, kwargs = last_call(api)
    assert args == ('GET', 'https://os.example.test:4443/rest/v1/object-webhook-targets')
    assert kwargs['headers']['x-emc-namespace'] == 'production'


def test_list_returns_items_and_resume_token(api):
    api.api_client.rest_client.request.return_value = make_response(
        payload={'object_webhook_target': [{'name': 'a'}, {'name': 'b'}], 'pagination': {'resume-token': 'abc123'}})
    result = api.list_webhook_targets(namespace='production', limit=2)
    assert result == {'items': [{'name': 'a'}, {'name': 'b'}], 'resume_token': 'abc123'}


def test_list_last_page_has_no_resume_token(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': [{'name': 'a'}]})
    result = api.list_webhook_targets(namespace='production')
    assert result == {'items': [{'name': 'a'}], 'resume_token': None}


def test_list_appends_wildcard_to_prefix(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    api.list_webhook_targets(namespace='production', prefix='pagerduty')
    url = last_call(api)[0][1]
    assert 'prefix=pagerduty%2A' in url or 'prefix=pagerduty*' in url


def test_list_does_not_double_append_wildcard(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    api.list_webhook_targets(namespace='production', prefix='pagerduty*')
    url = last_call(api)[0][1]
    assert url.count('pagerduty') == 1
    assert '**' not in url


def test_list_sends_marker_as_resume_token_query_param(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    api.list_webhook_targets(namespace='production', marker='abc123')
    url = last_call(api)[0][1]
    assert 'resume-token=abc123' in url


def test_list_with_no_items_key_falls_back_to_empty_list(api):
    api.api_client.rest_client.request.return_value = make_response(payload={})
    result = api.list_webhook_targets(namespace='production')
    assert result == {'items': [], 'resume_token': None}


# --- timing ---

def test_timing_is_empty_before_any_call(api):
    assert api.timing() == {}


def test_timing_of_a_get_has_only_get_seconds(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'name': 'x'})
    api.get_webhook_target('x', namespace='production')
    assert set(api.timing()) == {'get_seconds'}


def test_timing_of_create_with_readback(api):
    api.api_client.rest_client.request.side_effect = [
        make_response(status=404, raw=b'{}'), make_response(payload={'name': 'x'}), make_response(payload={'name': 'x'})]
    try:
        api.get_webhook_target('x', namespace='production')
    except Exception:
        pass
    api.create_webhook_target({'name': 'x'}, namespace='production')
    api.get_webhook_target('x', namespace='production')
    timing = api.timing()
    assert set(timing) == {'get_seconds', 'post_seconds', 'readback_get_seconds'}


def test_timing_uses_the_first_get_and_the_last_get(api):
    api.call_seconds = [('GET', 0.5), ('PATCH', 0.3), ('GET', 0.2), ('GET', 0.25)]
    assert api.timing() == {'get_seconds': 0.5, 'patch_seconds': 0.3, 'readback_get_seconds': 0.25}


def test_failed_call_is_still_timed(api):
    api.api_client.rest_client.request.return_value = make_response(status=500, raw=b'{"description": "boom"}')
    with pytest.raises(ApiException):
        api.get_webhook_target('x', namespace='production')
    assert [verb for verb, _seconds in api.call_seconds] == ['GET']


# --- requests use the configured timeout ---

def test_requests_use_the_default_timeout_of_30_seconds(api):
    api.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    api.list_webhook_targets(namespace='production')
    calls = api.api_client.rest_client.request.call_args_list
    assert calls[-1].kwargs['_request_timeout'] == 30


@pytest.mark.parametrize('timeout', [1, 5, 120])
def test_requests_use_the_given_timeout(timeout):
    wrapper = WebhookApi(make_client(), timeout=timeout)
    wrapper.api_client.rest_client.request.return_value = make_response(payload={'object_webhook_target': []})
    wrapper.list_webhook_targets(namespace='production')
    calls = wrapper.api_client.rest_client.request.call_args_list
    assert calls[-1].kwargs['_request_timeout'] == timeout


# --- describe_error ---

PARAMS = {'objectscale_host': 'h1', 'objectscale_port': 4443, 'objectscale_username': 'alice', 'objectscale_password': 'S3cret-pw!'}
LOGIN_401 = ('ObjectScale login failed (HTTP 401): b\'<?xml version="1.0"?><error><code>401</code>'
             '<description>Unauthorized</description></error>\'')


def test_permission_denied_write_shows_write_role_hint():
    message = wa.describe_error(wa.ApiException(status=403, body='{"details": "Insufficient permissions for user alice"}'),
                                'Failed to create the webhook target', PARAMS, write=True)
    assert message == ('Failed to create the webhook target: Insufficient permissions for user alice '
                       '(the SYSTEM_ADMIN or NAMESPACE_ADMIN role is required for webhook target write operations)')


def test_permission_denied_read_shows_read_role_hint_with_monitor():
    message = wa.describe_error(wa.ApiException(status=403, body='{"details": "Insufficient permissions for user bob"}'),
                                'Failed to list webhook targets', PARAMS, write=False)
    assert 'SYSTEM_MONITOR' in message
    assert 'Insufficient permissions for user bob' in message


def test_permission_denied_without_server_reason_still_names_role():
    message = wa.describe_error(wa.ApiException(status=403, body='{}'), 'Failed', PARAMS, write=True)
    assert message == 'Failed: Insufficient permissions (the SYSTEM_ADMIN or NAMESPACE_ADMIN role is required for webhook target write operations)'


def test_authentication_failure_has_fixed_guidance_without_response_body():
    error = wa.ApiException(status=401, body='{"description": "Unauthorized"}')
    message = wa.describe_error(error, 'Failed to read the webhook target', PARAMS)
    assert message == ('Authentication failed for user alice at h1:4443: invalid or expired credentials. '
                       'Check objectscale_username and objectscale_password, and whether the account is locked or expired.')
    assert '<?xml' not in message and 'S3cret-pw!' not in message


def test_authentication_failure_from_login_helper_text():
    message = wa.describe_error(Exception(LOGIN_401), 'Failed', PARAMS)
    assert message.startswith('Authentication failed for user alice')


def test_certificate_failure_has_guidance():
    error = Exception("HTTPSConnectionPool(host='h1', port=4443): Caused by SSLError(SSLCertVerificationError(1, "
                      "'[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate'))")
    message = wa.describe_error(error, 'Failed', PARAMS)
    assert message == ("Failed to connect to ObjectScale at h1:4443: the certificate could not be verified. "
                       "Trust the cluster's CA certificate, or set validate_certs=false in test environments only.")


def test_connection_failure_keeps_endpoint_and_reason():
    assert wa.describe_error(OSError('Connection refused'), 'Failed', PARAMS) == \
        'Failed to connect to ObjectScale at h1:4443: Connection refused'


def test_other_api_error_keeps_server_message():
    message = wa.describe_error(wa.ApiException(status=400, body='{"description": "Name must be A-Z, a-z, 0-9"}'),
                                'Failed to create the webhook target', PARAMS)
    assert message == 'Failed to create the webhook target: Name must be A-Z, a-z, 0-9'


def test_value_error_is_passed_through():
    error = ValueError('Unexpected webhook target response: not valid JSON')
    assert wa.describe_error(error, 'Failed', PARAMS) == str(error)


# --- build_timing ---

def test_build_timing_adds_login_and_module_seconds():
    fake_api = MagicMock()
    fake_api.timing.return_value = {'get_seconds': 0.5}
    with pytest.MonkeyPatch.context() as patch_env:
        patch_env.setattr(wa, 'monotonic', lambda: 12.5)
        result = wa.build_timing(fake_api, 0.834, 10.0)
    assert result == {'login_seconds': 0.83, 'get_seconds': 0.5, 'module_seconds': 2.5}
