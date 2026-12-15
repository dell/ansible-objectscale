# -*- coding: utf-8 -*-
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for the notification_target module."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from unittest.mock import MagicMock, patch

import pytest

from ansible_collections.dellemc.objectscale.tests.unit.plugins.module_utils.mock_webhook_api import (  # noqa: E402
    BASE_PARAMS,
    SAMPLE_WEBHOOK_TARGET,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (  # noqa: E402
    ForbiddenException,
    NotFoundException,
)
from ansible_collections.dellemc.objectscale.plugins.modules import notification_target as nt  # noqa: E402

CONNECTION_KEYS = ('objectscale_host', 'objectscale_port', 'objectscale_username',
                   'objectscale_password', 'validate_certs', 'timeout')
TARGET_KEYS = ('name', 'namespace', 'state', 'url', 'auth_token', 'ca_certificate',
               'pre_backoff_retries', 'backoff_retries', 'comment', 'is_enabled')


class FailJson(Exception):
    def __init__(self, msg, **kwargs):
        super().__init__(msg)
        self.msg = msg
        self.kwargs = kwargs


class ExitJson(Exception):
    def __init__(self, **kwargs):
        super().__init__()
        self.kwargs = kwargs


def raise_failure(**kwargs):
    raise FailJson(**kwargs)


def raise_exit(**kwargs):
    raise ExitJson(**kwargs)


@pytest.fixture(autouse=True)
def socket_timeout():
    """Stops main() from changing the real socket default timeout of the test process."""
    with patch('socket.setdefaulttimeout') as mocked:
        yield mocked


def make_params(**overrides):
    """Connection options plus every target option defaulting to None, like Ansible does."""
    params = {k: BASE_PARAMS[k] for k in CONNECTION_KEYS}
    params.update({k: None for k in TARGET_KEYS})
    params['name'] = 'pagerdutyalerts'
    params['namespace'] = 'production'
    params['state'] = 'present'
    params.update(overrides)
    return params


def run_main(params, current=None, confirmed=None, get_error=None, mutate_error=None, check_mode=False, diff=False):
    """Runs main() with a mocked module and WebhookApi.

    ``current`` is the target returned by the first GET (``None`` means "does not exist").
    ``confirmed``, if given, is returned by the follow-up GET after a create/update (simulating
    the authoritative server state after the mutation); defaults to ``current`` when omitted.
    Returns ``(module, api, result)``, where ``result`` is the ``FailJson``/``ExitJson``
    exception instance that the mocked ``fail_json``/``exit_json`` raised.
    """
    module = MagicMock()
    module.params = params
    module.check_mode = check_mode
    module._diff = diff
    module.fail_json.side_effect = raise_failure
    module.exit_json.side_effect = raise_exit
    api = MagicMock()
    if get_error is not None:
        api.get_webhook_target.side_effect = get_error
    else:
        api.get_webhook_target.side_effect = [current, confirmed if confirmed is not None else current]
    if mutate_error is not None:
        api.create_webhook_target.side_effect = mutate_error
        api.update_webhook_target.side_effect = mutate_error
        api.delete_webhook_target.side_effect = mutate_error
    api.timing.return_value = {}

    with patch(f'{nt.__name__}.AnsibleModule', return_value=module), \
         patch(f'{nt.__name__}.utils.get_objectscale_connection', return_value=MagicMock()), \
         patch(f'{nt.__name__}.WebhookApi', return_value=api):
        try:
            nt.main()
        except (FailJson, ExitJson) as result:
            return module, api, result
    raise AssertionError("main() did not call fail_json or exit_json")


# --- client-side validation ---

@pytest.mark.parametrize('name', ['invalid-name', 'name with spaces', 'name!@#', '', 'a' * 64])
def test_invalid_name_fails_before_any_api_call(name):
    params = make_params(name=name, url='https://example.test')
    _module, _api, result = run_main(params)
    assert isinstance(result, FailJson)
    assert 'Validation error' in result.msg and 'name' in result.msg


@pytest.mark.parametrize('name', ['pagerdutyalerts', 'a', 'A1b2C3', 'a' * 63])
def test_valid_names_pass_name_validation(name):
    assert nt.validate_name(name) is None


@pytest.mark.parametrize('field,value', [('pre_backoff_retries', -1), ('pre_backoff_retries', 11),
                                         ('backoff_retries', -1), ('backoff_retries', 24)])
def test_invalid_retry_range_fails_before_any_api_call(field, value):
    params = make_params(url='https://example.test', **{field: value})
    _module, _api, result = run_main(params)
    assert isinstance(result, FailJson)
    assert 'Validation error' in result.msg and field in result.msg


@pytest.mark.parametrize('field,value', [('pre_backoff_retries', 0), ('pre_backoff_retries', 10),
                                         ('backoff_retries', 0), ('backoff_retries', 23)])
def test_valid_retry_range_boundaries_pass(field, value):
    assert nt.validate_ranges({field: value}) is None


def test_comment_too_long_fails_before_any_api_call():
    params = make_params(url='https://example.test', comment='x' * 1001)
    _module, _api, result = run_main(params)
    assert isinstance(result, FailJson)
    assert 'Validation error' in result.msg and 'comment' in result.msg


def test_comment_at_max_length_passes():
    assert nt.validate_comment('x' * 1000) is None


@pytest.mark.parametrize('comment', ['test-target', 'target_test', 'hyphen-in-middle', 'trailing-hyphen-', '-leading-hyphen'])
def test_comment_invalid_charset_fails(comment):
    result = nt.validate_comment(comment)
    assert result is not None
    assert 'comment' in result.lower()


@pytest.mark.parametrize('comment', ['test target', 'has@symbol', 'ok!mark', 'question?mark', 'equals=value', 'quote"mark', 'has.dot'])
def test_comment_valid_charset_passes(comment):
    assert nt.validate_comment(comment) is None


def test_validation_failure_makes_no_connection(monkeypatch):
    params = make_params(name='invalid name!')
    connect = MagicMock()
    monkeypatch.setattr(f'{nt.__name__}.utils.get_objectscale_connection', connect)
    _module, _api, result = run_main(params)
    assert isinstance(result, FailJson)
    connect.assert_not_called()


# --- create ---

def test_create_with_minimal_parameters():
    params = make_params(url='https://hooks.slack.com/myurl')
    _module, _api, result = run_main(params, current=None, confirmed=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    assert result.kwargs['changed'] is True
    assert result.kwargs['notification_target']['name'] == 'pagerdutyalerts'


def test_create_requires_url():
    params = make_params(url=None)
    _module, _api, result = run_main(params, current=None)
    assert isinstance(result, FailJson)
    assert 'url is required' in result.msg


def test_create_with_all_properties_returns_confirmed_state():
    """The post-create GET (``confirmed``) reflects a real ObjectScale response, which per the
    ER's R4 finding — and confirmed directly against a live ObjectScale 4.4 array on
    2026-11-11 — never includes auth_token/ca_certificate at all, even immediately after they
    were just set. ``apply_blind_field_knowledge()`` overrides auth_token_set/ca_certificate_set
    to True using the current run's params (the only moment the module can ever know), rather
    than leaving them at the always-False value a bare GET readback would otherwise produce.
    """
    params = make_params(url='https://events.pagerduty.com/webhook', auth_token='dummy-token',
                         ca_certificate='-----BEGIN CERT-----', pre_backoff_retries=3,
                         backoff_retries=5, comment='PagerDuty integration', is_enabled=True)
    _module, _api, result = run_main(params, current=None, confirmed=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    kwargs = result.kwargs
    assert kwargs['changed'] is True
    assert kwargs['notification_target']['url'] == SAMPLE_WEBHOOK_TARGET['url']
    assert kwargs['notification_target']['auth_token_set'] is True
    assert kwargs['notification_target']['ca_certificate_set'] is True
    assert 'auth_token' not in kwargs['notification_target']
    assert 'ca_certificate' not in kwargs['notification_target']
    assert kwargs['audit'] == {'operation': 'create', 'target_name': 'pagerdutyalerts',
                               'namespace': 'production', 'outcome': 'success'}


def test_create_without_blind_fields_reports_not_set():
    """When auth_token/ca_certificate are not provided at all, the override in
    ``apply_blind_field_knowledge()`` must not flip the GET readback's False to True."""
    params = make_params(url='https://events.pagerduty.com/webhook')
    _module, _api, result = run_main(params, current=None, confirmed=dict(SAMPLE_WEBHOOK_TARGET))
    assert result.kwargs['notification_target']['auth_token_set'] is False
    assert result.kwargs['notification_target']['ca_certificate_set'] is False


def test_create_check_mode_predicts_auth_token_set_from_payload():
    """Unlike the real round-trip (see above), check mode never calls the API, so it can
    accurately predict auth_token_set/ca_certificate_set directly from what was provided."""
    params = make_params(url='https://example.test', auth_token='dummy-token', ca_certificate='cert-pem')
    _module, _api, result = run_main(params, current=None, check_mode=True)
    predicted = result.kwargs['notification_target']
    assert predicted['auth_token_set'] is True
    assert predicted['ca_certificate_set'] is True
    assert 'auth_token' not in predicted and 'ca_certificate' not in predicted


def test_create_check_mode_does_not_call_create():
    params = make_params(url='https://example.test')
    _module, api, result = run_main(params, current=None, check_mode=True)
    assert isinstance(result, ExitJson)
    assert result.kwargs['changed'] is True
    api.create_webhook_target.assert_not_called()


def test_create_check_mode_predicts_provided_fields():
    params = make_params(url='https://example.test', comment='preview', is_enabled=True)
    _module, _api, result = run_main(params, current=None, check_mode=True)
    predicted = result.kwargs['notification_target']
    assert predicted['url'] == 'https://example.test'
    assert predicted['comment'] == 'preview'
    assert predicted['is_enabled'] is True


def test_create_warns_about_endpoint_reachability():
    params = make_params(url='https://example.test')
    module, _api, result = run_main(params, current=None)
    assert isinstance(result, ExitJson)
    module.warn.assert_called_once()
    assert 'reachable' in module.warn.call_args[0][0]


def test_create_insufficient_permissions():
    params = make_params(url='https://example.test')
    error = ForbiddenException(status=403, body='{"details": "Insufficient permissions"}')
    _module, _api, result = run_main(params, current=None, mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.msg == nt.INSUFFICIENT_PERMISSIONS_MESSAGE
    assert result.kwargs['audit']['outcome'] == 'failure'


def test_create_api_error_reports_failure_audit():
    params = make_params(url='https://example.test')
    error = ValueError('boom')
    _module, _api, result = run_main(params, current=None, mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.kwargs['audit'] == {'operation': 'create', 'target_name': 'pagerdutyalerts',
                                      'namespace': 'production', 'outcome': 'failure'}


# --- update ---

def test_update_idempotent_when_nothing_changed():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5)
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    assert result.kwargs['changed'] is False


def test_update_comparable_fields_only():
    params = make_params(url='https://events.pagerduty.com/webhook/v2', comment='Updated PagerDuty integration')
    _module, api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    api.update_webhook_target.assert_called_once()
    _urn, payload, _namespace = api.update_webhook_target.call_args[0]
    assert payload == {'url': 'https://events.pagerduty.com/webhook/v2', 'comment': 'Updated PagerDuty integration'}
    assert result.kwargs['changed'] is True


def test_update_blind_field_always_reports_changed():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5, auth_token='dummy-token-new')
    _module, api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    assert result.kwargs['changed'] is True
    payload = api.update_webhook_target.call_args[0][1]
    assert payload == {'auth_token': 'dummy-token-new'}
    # Rotating the auth_token is the only moment this run can know it is set — verified against
    # a live array that the follow-up GET never reports it (see apply_blind_field_knowledge()).
    assert result.kwargs['notification_target']['auth_token_set'] is True
    assert result.kwargs['notification_target']['ca_certificate_set'] is False


def test_update_both_blind_fields_provided():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5,
                         auth_token='dummy-token-rotated', ca_certificate='new-cert-pem')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), diff=True)
    diff = result.kwargs['diff']
    assert diff['before']['auth_token'] == '(not comparable)' and diff['after']['auth_token'] == '(provided)'
    assert diff['before']['ca_certificate'] == '(not comparable)' and diff['after']['ca_certificate'] == '(provided)'


def test_update_retry_fields_standard_idempotency_no_change():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5)
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    assert result.kwargs['changed'] is False


def test_update_retry_field_change_sends_only_changed_field():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=7, backoff_retries=5)
    _module, api, _result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    payload = api.update_webhook_target.call_args[0][1]
    assert payload == {'pre_backoff_retries': '7'}


def test_update_retry_field_diff_shows_real_values_not_blind_notation():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=7, backoff_retries=5)
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), diff=True)
    diff = result.kwargs['diff']
    assert diff['before']['pre_backoff_retries'] == 3
    assert diff['after']['pre_backoff_retries'] == 7


def test_update_check_mode_does_not_call_update():
    params = make_params(url='https://events.pagerduty.com/webhook/v3')
    _module, api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), check_mode=True)
    assert result.kwargs['changed'] is True
    api.update_webhook_target.assert_not_called()


def test_update_check_mode_blind_field_only():
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5, auth_token='new-token')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), check_mode=True)
    assert result.kwargs['changed'] is True


def test_update_insufficient_permissions():
    params = make_params(url='https://new.test')
    error = ForbiddenException(status=403, body='{"details": "Insufficient permissions"}')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.msg == nt.INSUFFICIENT_PERMISSIONS_MESSAGE


def test_update_non_permission_api_error_includes_action_and_server_message():
    params = make_params(url='https://new.test')
    error = nt.ApiException(status=400, body='{"description": "Name must be A-Z, a-z, 0-9"}')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.msg == 'Failed to update the webhook target: Name must be A-Z, a-z, 0-9'


def test_update_is_enabled_diff_shows_real_before_after_values():
    current = dict(SAMPLE_WEBHOOK_TARGET, is_enabled='false')
    params = make_params(url=SAMPLE_WEBHOOK_TARGET['url'], comment=SAMPLE_WEBHOOK_TARGET['comment'],
                         is_enabled=True, pre_backoff_retries=3, backoff_retries=5)
    _module, _api, result = run_main(params, current=current, diff=True)
    diff = result.kwargs['diff']
    assert diff['before']['is_enabled'] is False
    assert diff['after']['is_enabled'] is True


def test_update_uses_id_from_current_as_urn():
    params = make_params(url='https://new.test')
    _module, api, _result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    urn = api.update_webhook_target.call_args[0][0]
    assert urn == SAMPLE_WEBHOOK_TARGET['id']


# --- delete ---

def test_delete_existing_target():
    params = make_params(state='absent')
    _module, api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET))
    assert result.kwargs['changed'] is True
    api.delete_webhook_target.assert_called_once_with(SAMPLE_WEBHOOK_TARGET['id'], 'production')
    assert result.kwargs['audit'] == {'operation': 'delete', 'target_name': 'pagerdutyalerts',
                                      'namespace': 'production', 'outcome': 'success'}


def test_delete_nonexistent_target_is_idempotent_noop():
    params = make_params(state='absent')
    _module, api, result = run_main(params, current=None)
    assert result.kwargs['changed'] is False
    api.delete_webhook_target.assert_not_called()


def test_delete_check_mode_does_not_call_delete():
    params = make_params(state='absent')
    _module, api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), check_mode=True)
    assert result.kwargs['changed'] is True
    api.delete_webhook_target.assert_not_called()


def test_delete_non_permission_api_error_includes_action_and_server_message():
    params = make_params(state='absent')
    error = nt.ApiException(status=400, body='{"description": "Target is in use"}')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.msg == 'Failed to delete the webhook target: Target is in use'


def test_delete_insufficient_permissions():
    params = make_params(state='absent')
    error = ForbiddenException(status=403, body='{"details": "Insufficient permissions"}')
    _module, _api, result = run_main(params, current=dict(SAMPLE_WEBHOOK_TARGET), mutate_error=error)
    assert isinstance(result, FailJson)
    assert result.msg == nt.INSUFFICIENT_PERMISSIONS_MESSAGE
    assert result.kwargs['audit']['outcome'] == 'failure'


# --- connection / lookup errors ---

def test_lookup_failure_fails_with_readable_message():
    params = make_params(url='https://example.test')
    _module, _api, result = run_main(params, get_error=NotFoundException(status=404, body='{}'))
    assert isinstance(result, FailJson)
    assert 'Failed to read the current webhook target' in result.msg


def test_connection_failure_is_readable():
    """The generic connection-failure branch of describe_error() names the endpoint and reason,
    matching the security_config_api.py precedent — it does not repeat the caller's ``action``
    text for this particular branch (see test_connection_failure_keeps_endpoint_and_reason in
    test_webhook_api.py)."""
    params = make_params(url='https://example.test')
    _module, _api, result = run_main(params, get_error=OSError('Connection refused'))
    assert isinstance(result, FailJson)
    assert result.msg == 'Failed to connect to ObjectScale at objectscale.example.test:4443: Connection refused'


# --- helper function unit tests ---

def test_sanitize_target_strips_blind_values_and_sets_booleans():
    raw = {'name': 'x', 'auth_token': 'secret', 'ca_certificate': '', 'is_enabled': 'true',
           'pre_backoff_retries': '3', 'backoff_retries': '5'}
    result = nt.sanitize_target(raw)
    assert 'auth_token' not in result and 'ca_certificate' not in result
    assert result['auth_token_set'] is True
    assert result['ca_certificate_set'] is False
    assert result['is_enabled'] is True
    assert result['pre_backoff_retries'] == 3 and result['backoff_retries'] == 5


def test_sanitize_target_none_returns_none():
    assert nt.sanitize_target(None) is None


def test_changed_comparable_fields_detects_type_cast_differences():
    current = {'url': 'https://old.test', 'is_enabled': 'true', 'pre_backoff_retries': '3'}
    params = {'url': 'https://old.test', 'is_enabled': True, 'pre_backoff_retries': 3,
              'comment': None, 'backoff_retries': None}
    assert nt.changed_comparable_fields(params, current) == {}


def test_changed_comparable_fields_detects_real_change():
    current = {'url': 'https://old.test'}
    params = {'url': 'https://new.test', 'comment': None, 'is_enabled': None,
              'pre_backoff_retries': None, 'backoff_retries': None}
    assert nt.changed_comparable_fields(params, current) == {'url': 'https://new.test'}


def test_provided_blind_fields_only_includes_non_none():
    params = {'auth_token': 'x', 'ca_certificate': None}
    assert nt.provided_blind_fields(params) == {'auth_token': 'x'}


def test_build_create_payload_only_includes_provided_fields():
    params = make_params(url='https://example.test', comment='hello')
    payload = nt.build_create_payload(params)
    assert payload == {'name': 'pagerdutyalerts', 'url': 'https://example.test', 'comment': 'hello'}


def test_to_api_value_bool_and_other_types():
    assert nt.to_api_value(True) == 'true'
    assert nt.to_api_value(False) == 'false'
    assert nt.to_api_value(7) == '7'
    assert nt.to_api_value('x') == 'x'


def test_build_audit_record_shape():
    assert nt.build_audit_record('create', 'x', 'ns', 'success') == {
        'operation': 'create', 'target_name': 'x', 'namespace': 'ns', 'outcome': 'success'}


def test_main_is_callable():
    """Smoke test matching the collection's convention (e.g. TestBucketMain)."""
    assert callable(nt.main)
