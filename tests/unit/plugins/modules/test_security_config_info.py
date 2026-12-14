# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for the security_config_info module."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from unittest.mock import ANY, MagicMock, patch

import pytest

from ansible_collections.dellemc.objectscale.tests.unit.plugins.module_utils.mock_security_config_api import (  # noqa: E402
    BASE_PARAMS,
    SAMPLE_SECURITY_CONFIG,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (  # noqa: E402
    ForbiddenException,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import FIELD_MAP  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.modules import security_config_info as info  # noqa: E402

MODULE = 'ansible_collections.dellemc.objectscale.plugins.modules.security_config_info'

CONNECTION_KEYS = ('objectscale_host', 'objectscale_port', 'objectscale_username',
                   'objectscale_password', 'validate_certs', 'timeout')


class FailJson(Exception):
    pass


class ExitJson(Exception):
    pass


def raise_failure(**kwargs):
    raise FailJson(kwargs['msg'])


def raise_exit(**kwargs):
    raise ExitJson(kwargs)


@pytest.fixture(autouse=True)
def socket_timeout():
    """Stops main() from changing the real socket default timeout of the test process."""
    with patch('socket.setdefaulttimeout') as mocked:
        yield mocked


def run_info(raw=None, get_error=None, check_mode=False, conn_error=None, **param_overrides):
    """Runs main() with a mocked module and API. Returns (module, api, result-or-None, failure-or-None)."""
    module = MagicMock()
    module.params = {k: BASE_PARAMS[k] for k in CONNECTION_KEYS}
    module.params.update(param_overrides)
    module.check_mode = check_mode
    module.fail_json.side_effect = raise_failure
    module.exit_json.side_effect = raise_exit
    api = MagicMock()
    if get_error is not None:
        api.get_security_config.side_effect = get_error
    else:
        api.get_security_config.return_value = dict(SAMPLE_SECURITY_CONFIG if raw is None else raw)
    result = failure = None
    conn_kwargs = {'side_effect': conn_error} if conn_error is not None else {}
    with patch(f'{MODULE}.AnsibleModule', return_value=module), \
            patch(f'{MODULE}.utils.get_objectscale_connection', **conn_kwargs), \
            patch(f'{MODULE}.SecurityConfigApi', return_value=api) as api_cls:
        module.api_cls = api_cls
        try:
            info.main()
        except ExitJson as e:
            result = e.args[0]
        except FailJson as e:
            failure = e
    return module, api, result, failure


class TestArgumentSpec:

    def test_only_connection_options_and_check_mode_supported(self):
        captured = {}

        def fake_module(argument_spec, **kwargs):
            captured['spec'] = argument_spec
            captured['kwargs'] = kwargs
            module = MagicMock()
            module.params = {k: BASE_PARAMS[k] for k in CONNECTION_KEYS}
            module.exit_json.side_effect = raise_exit
            return module

        with patch(f'{MODULE}.AnsibleModule', side_effect=fake_module), \
                patch(f'{MODULE}.utils.get_objectscale_connection'), \
                patch(f'{MODULE}.SecurityConfigApi') as api_cls:
            api_cls.return_value.get_security_config.return_value = dict(SAMPLE_SECURITY_CONFIG)
            with pytest.raises(ExitJson):
                info.main()
        spec = captured['spec']
        assert set(spec) == set(CONNECTION_KEYS)
        assert not set(spec) & set(FIELD_MAP) and 'state' not in spec
        assert spec['objectscale_password']['no_log'] is True
        assert captured['kwargs'] == {'supports_check_mode': True}


class TestQuery:

    def test_returns_all_18_fields_in_four_categories(self):
        _module, api, result, failure = run_info()
        assert failure is None
        config = result['security_config']
        assert list(config) == ['password_policy', 'account_lockout', 'session_management', 'user_agreement']
        assert {k: len(v) for k, v in config.items()} == {
            'password_policy': 11, 'account_lockout': 2, 'session_management': 4, 'user_agreement': 1}
        assert {name for fields in config.values() for name in fields} == set(FIELD_MAP)
        api.get_security_config.assert_called_once()

    def test_values_are_native_types(self):
        _module, _api, result, _failure = run_info()
        config = result['security_config']
        assert config['password_policy']['password_rules_enabled'] is False
        assert config['password_policy']['password_min_total_char_count'] == 8
        assert config['account_lockout']['user_inactive_lock_days'] == 35
        assert config['session_management']['session_max_ui_idle_time_minutes'] == 15
        assert config['user_agreement']['user_agreement_text'] == ''

    def test_reflects_the_cluster_values(self):
        raw = dict(SAMPLE_SECURITY_CONFIG, passwordRulesEnabled='true', sessionMaxIdleTimeMinutes='45',
                   userAgreementText='Authorized use only')
        _module, _api, result, _failure = run_info(raw=raw)
        config = result['security_config']
        assert config['password_policy']['password_rules_enabled'] is True
        assert config['session_management']['session_max_idle_time_minutes'] == 45
        assert config['user_agreement']['user_agreement_text'] == 'Authorized use only'

    def test_raw_api_response_is_not_returned(self):
        _module, _api, result, _failure = run_info()
        assert set(result) == {'changed', 'security_config', 'timing'}
        assert 'passwordRulesEnabled' not in str(result)

    def test_never_writes(self):
        _module, api, _result, _failure = run_info()
        api.update_security_config.assert_not_called()


class TestChangedAndCheckMode:

    @pytest.mark.parametrize('check_mode', [False, True])
    def test_always_changed_false(self, check_mode):
        _module, _api, result, _failure = run_info(check_mode=check_mode)
        assert result['changed'] is False

    def test_changed_false_regardless_of_settings(self):
        raw = {k: ('1' if v.isdigit() else v) for k, v in SAMPLE_SECURITY_CONFIG.items()}
        _module, _api, result, _failure = run_info(raw=raw)
        assert result['changed'] is False

    def test_check_mode_still_returns_the_settings(self):
        _module, api, result, _failure = run_info(check_mode=True)
        api.get_security_config.assert_called_once()
        assert result['security_config']['password_policy']['password_min_total_char_count'] == 8

    def test_no_diff_is_returned(self):
        _module, _api, result, _failure = run_info()
        assert 'diff' not in result


class TestErrors:

    def test_connection_failure_names_endpoint_and_reason(self):
        _module, api, _result, failure = run_info(conn_error=OSError('Connection timed out'),
                                                  objectscale_host='192.0.2.9', objectscale_port=4443)
        assert str(failure) == "Failed to connect to ObjectScale at 192.0.2.9:4443: Connection timed out"
        api.get_security_config.assert_not_called()

    def test_connection_failure_does_not_leak_the_password(self):
        _module, _api, _result, failure = run_info(conn_error=OSError('boom'), objectscale_password='dummy-test-pw')
        assert 'dummy-test-pw' not in str(failure)

    def test_transport_error_while_reading_is_a_connection_failure(self):
        _module, _api, _result, failure = run_info(get_error=OSError('Connection reset'))
        assert str(failure) == f"Failed to connect to ObjectScale at {BASE_PARAMS['objectscale_host']}:4443: Connection reset"

    def test_api_error_is_reported_with_the_server_message(self):
        error = ForbiddenException(status=403, reason='Forbidden', body='{"description": "Access denied"}')
        _module, _api, _result, failure = run_info(get_error=error)
        assert str(failure) == "Failed to read the security settings: Access denied"

    def test_unexpected_response_is_reported(self):
        _module, _api, _result, failure = run_info(get_error=ValueError("Unexpected security config response"))
        assert str(failure) == "Unexpected security config response"

    def test_invalid_value_in_response_is_reported(self):
        raw = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='abc')
        _module, _api, _result, failure = run_info(raw=raw)
        assert 'abc' in str(failure)


class TestTimeout:

    def test_the_timeout_option_limits_the_login_and_the_request(self, socket_timeout):
        module, _api, result, failure = run_info(timeout=4)
        assert failure is None and result['changed'] is False
        socket_timeout.assert_called_once_with(4)
        module.api_cls.assert_called_once_with(ANY, timeout=4)

    def test_default_timeout_is_30_seconds(self, socket_timeout):
        module, _api, _result, _failure = run_info()
        socket_timeout.assert_called_once_with(30)
        module.api_cls.assert_called_once_with(ANY, timeout=30)

    @pytest.mark.parametrize('timeout', [0, -1])
    def test_timeout_below_one_is_rejected_before_any_connection(self, socket_timeout, timeout):
        _module, api, _result, failure = run_info(timeout=timeout)
        assert str(failure) == f"Validation error: timeout must be >= 1 (got {timeout})"
        socket_timeout.assert_not_called()
        api.get_security_config.assert_not_called()


class TestTiming:

    def test_timing_is_returned(self):
        timing = {'login_seconds': 0.8, 'get_seconds': 0.7, 'module_seconds': 1.6}
        with patch(f'{MODULE}.build_timing', return_value=timing) as build:
            _module, api, result, failure = run_info()
        assert failure is None
        assert result['timing'] == timing
        build.assert_called_once_with(api, ANY, ANY)

    def test_timing_is_not_returned_on_failure(self):
        with patch(f'{MODULE}.build_timing') as build:
            module, _api, result, failure = run_info(get_error=RuntimeError('down'))
        assert result is None and failure is not None
        assert 'timing' not in module.fail_json.call_args.kwargs
        build.assert_not_called()
