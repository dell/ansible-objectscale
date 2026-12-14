# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for the security_config module."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from unittest.mock import ANY, MagicMock, patch

import pytest

from ansible_collections.dellemc.objectscale.tests.unit.plugins.module_utils.mock_security_config_api import (  # noqa: E402
    BASE_PARAMS,
    SAMPLE_SECURITY_CONFIG,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (  # noqa: E402
    BadRequestException,
    ForbiddenException,
    ServiceException,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.security_config_api import FIELD_MAP  # noqa: E402
from ansible_collections.dellemc.objectscale.plugins.modules import security_config as sc  # noqa: E402

MODULE = 'ansible_collections.dellemc.objectscale.plugins.modules.security_config'

CONNECTION_KEYS = ('objectscale_host', 'objectscale_port', 'objectscale_username',
                   'objectscale_password', 'validate_certs', 'timeout')


class FailJson(Exception):
    def __init__(self, msg, **kwargs):
        super().__init__(msg)
        self.kwargs = kwargs


class ExitJson(Exception):
    pass


def raise_failure(**kwargs):
    raise FailJson(**kwargs)


def raise_exit(**kwargs):
    raise ExitJson(kwargs)


@pytest.fixture(autouse=True)
def socket_timeout():
    """Stops main() from changing the real socket default timeout of the test process."""
    with patch('socket.setdefaulttimeout') as mocked:
        yield mocked


def make_params(**settings):
    """Connection options plus every setting defaulting to None, like Ansible does."""
    params = {k: BASE_PARAMS[k] for k in CONNECTION_KEYS}
    params.update({name: None for name in FIELD_MAP})
    params.update(settings)
    return params


def run_main(params, current=None, api_error=None, confirmed=None, get_error=None, check_mode=False, diff=False):
    """Runs main() with a mocked module and API. Returns (module, api, FailJson-or-None).

    ``current`` is the state read first; ``confirmed`` (if given) is what the GET after the update returns.
    """
    module = MagicMock()
    module.params = params
    module.check_mode = check_mode
    module._diff = diff
    module.fail_json.side_effect = raise_failure
    module.exit_json.side_effect = raise_exit
    api = MagicMock()
    current_state = dict(SAMPLE_SECURITY_CONFIG if current is None else current)
    cluster = dict(current_state)

    def apply_update(body):
        if api_error is not None:
            raise api_error
        cluster.update(body)
        return True

    api.update_security_config.side_effect = apply_update
    if get_error is not None:
        api.get_security_config.side_effect = get_error
    elif confirmed is not None:
        api.get_security_config.side_effect = [current_state, dict(confirmed)]
    else:
        api.get_security_config.side_effect = lambda: dict(cluster)
    failure = None
    with patch(f'{MODULE}.AnsibleModule', return_value=module), \
            patch(f'{MODULE}.utils.get_objectscale_connection') as conn, \
            patch(f'{MODULE}.SecurityConfigApi', return_value=api) as api_cls, \
            patch(f'{MODULE}.sleep'):
        try:
            sc.main()
        except ExitJson:
            pass
        except FailJson as e:
            failure = e
    module.conn = conn
    module.api_cls = api_cls
    return module, api, failure


class TestArgumentSpec:

    def test_18_setting_parameters_with_expected_types(self):
        captured = {}

        def fake_module(argument_spec, **kwargs):
            captured['spec'] = argument_spec
            captured['kwargs'] = kwargs
            module = MagicMock()
            module.params = make_params(password_min_total_char_count=12)
            module.fail_json.side_effect = FailJson
            return module

        applied = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12')
        with patch(f'{MODULE}.AnsibleModule', side_effect=fake_module), \
                patch(f'{MODULE}.utils.get_objectscale_connection'), \
                patch(f'{MODULE}.SecurityConfigApi') as api_cls:
            api_cls.return_value.get_security_config.side_effect = [dict(SAMPLE_SECURITY_CONFIG), applied]
            sc.main()

        spec = captured['spec']
        settings = {k: v for k, v in spec.items() if k in FIELD_MAP}
        assert len(settings) == 18
        types = [v['type'] for v in settings.values()]
        assert types.count('bool') == 1 and types.count('int') == 16 and types.count('str') == 1
        assert spec['password_rules_enabled']['type'] == 'bool'
        assert spec['user_agreement_text']['type'] == 'str'
        assert all(not v.get('required') for v in settings.values())
        assert 'state' not in spec
        assert spec['objectscale_password']['no_log'] is True
        assert all(v['no_log'] is False for v in settings.values())
        assert captured['kwargs'].get('supports_check_mode') is True


class TestUpdateFlow:

    def test_no_setting_supplied_fails_without_api_call(self):
        module, api, failure = run_main(make_params())
        assert str(failure) == ("At least one security setting parameter must be specified. "
                                "Use security_config_info to query current settings.")
        module.conn.assert_not_called()
        api.update_security_config.assert_not_called()

    def test_password_policy_update_sends_camel_case_strings(self):
        module, api, failure = run_main(make_params(
            password_rules_enabled=True, password_min_total_char_count=12,
            password_min_uppercase_char_count=2, password_min_lowercase_char_count=2,
            password_min_numeric_char_count=2, password_min_special_char_count=3))
        assert failure is None
        api.update_security_config.assert_called_once_with({
            'passwordRulesEnabled': 'true', 'passwordMinTotalCharCount': '12',
            'passwordMinUppercaseCharCount': '2', 'passwordMinLowercaseCharCount': '2',
            'passwordMinNumericCharCount': '2', 'passwordMinSpecialCharCount': '3'})
        assert module.exit_json.call_args.kwargs['changed'] is True

    def test_session_update(self):
        _module, api, _failure = run_main(make_params(
            session_max_idle_time_minutes=30, session_max_ui_idle_time_minutes=25,
            session_max_active_count_per_user=50, session_max_life_time_minutes=600))
        api.update_security_config.assert_called_once_with({
            'sessionMaxIdleTimeMinutes': '30', 'sessionMaxUIIdleTimeMinutes': '25',
            'sessionMaxActiveCountPerUser': '50', 'sessionMaxLifeTimeMinutes': '600'})

    def test_account_lockout_update(self):
        _module, api, _failure = run_main(make_params(user_max_login_attempts=5, user_inactive_lock_days=90))
        api.update_security_config.assert_called_once_with({
            'userMaxLoginAttempts': '5', 'userInactiveLockDays': '90'})

    def test_user_agreement_update(self):
        module, api, _failure = run_main(make_params(user_agreement_text='Authorized use only'))
        api.update_security_config.assert_called_once_with({'userAgreementText': 'Authorized use only'})
        assert module.exit_json.call_args.kwargs['changed'] is True

    def test_empty_user_agreement_text_is_a_supplied_setting(self):
        _module, api, failure = run_main(make_params(user_agreement_text=''),
                                         current=dict(SAMPLE_SECURITY_CONFIG, userAgreementText='old banner'))
        assert failure is None
        api.update_security_config.assert_called_once_with({'userAgreementText': ''})

    def test_false_and_zero_like_values_are_sent(self):
        _module, api, _failure = run_main(make_params(password_rules_enabled=False),
                                          current=dict(SAMPLE_SECURITY_CONFIG, passwordRulesEnabled='true'))
        api.update_security_config.assert_called_once_with({'passwordRulesEnabled': 'false'})

    def test_combined_baseline_covers_all_categories(self):
        params = make_params(
            password_rules_enabled=True, password_min_total_char_count=14, password_max_total_char_count=64,
            password_min_uppercase_char_count=2, password_min_lowercase_char_count=2,
            password_min_numeric_char_count=2, password_min_special_char_count=2,
            password_min_char_change=4, password_expiry_days=90, password_min_life_time_hours=48,
            password_history_count=10, user_max_login_attempts=5, user_inactive_lock_days=60,
            session_max_active_count_per_user=10, session_max_life_time_minutes=600,
            session_max_idle_time_minutes=30, session_max_ui_idle_time_minutes=20,
            user_agreement_text='banner')
        module, api, failure = run_main(params)
        assert failure is None
        sent = api.update_security_config.call_args[0][0]
        assert set(sent) == set(FIELD_MAP.values()) and len(sent) == 18
        assert all(isinstance(v, str) for v in sent.values())
        assert module.exit_json.call_args.kwargs['changed'] is True

    def test_api_exception_fails_with_server_message(self):
        error = BadRequestException(status=400, reason='Bad Request',
                                    body='{"description": "Token idle UI time cannot be greater than token idle time."}')
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=error)
        assert 'Token idle UI time cannot be greater than token idle time.' in str(failure)

    def test_connection_failure_fails_cleanly(self):
        module = MagicMock()
        module.params = make_params(user_max_login_attempts=5)
        module.fail_json.side_effect = raise_failure
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=Exception('ObjectScale login failed (HTTP 401)')):
            with pytest.raises(FailJson, match='Authentication failed for user'):
                sc.main()

    def test_unexpected_get_response_fails_cleanly(self):
        module = MagicMock()
        module.params = make_params(user_max_login_attempts=5)
        module.fail_json.side_effect = raise_failure
        api = MagicMock()
        api.get_security_config.side_effect = ValueError("Unexpected security config response")
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection'), \
                patch(f'{MODULE}.SecurityConfigApi', return_value=api):
            with pytest.raises(FailJson, match='Unexpected security config response'):
                sc.main()


RANGE_REJECTIONS = [
    ('password_min_total_char_count', 5, 'must be >= 8'),
    ('password_min_total_char_count', 300, 'must be <= 256'),
    ('password_min_uppercase_char_count', 0, 'must be >= 1'),
    ('password_min_lowercase_char_count', 0, 'must be >= 1'),
    ('password_min_numeric_char_count', 0, 'must be >= 1'),
    ('password_min_special_char_count', 0, 'must be >= 1'),
    ('password_min_char_change', 1, 'must be >= 3'),
    ('password_expiry_days', 0, 'must be >= 1'),
    ('password_min_life_time_hours', 0, 'must be >= 1'),
    ('password_history_count', 0, 'must be >= 1'),
    ('user_max_login_attempts', 1, 'must be >= 3'),
    ('user_inactive_lock_days', 0, 'must be >= 1'),
    ('session_max_active_count_per_user', 1, 'must be >= 2'),
    ('session_max_idle_time_minutes', 5, 'must be >= 15'),
    ('session_max_ui_idle_time_minutes', 5, 'must be >= 10'),
]

RANGE_BOUNDARIES = [
    ('password_min_total_char_count', 8), ('password_min_total_char_count', 256),
    ('password_min_uppercase_char_count', 1), ('password_min_lowercase_char_count', 1),
    ('password_min_numeric_char_count', 1), ('password_min_special_char_count', 1),
    ('password_min_char_change', 3), ('password_expiry_days', 1),
    ('password_min_life_time_hours', 1), ('password_history_count', 1),
    ('user_max_login_attempts', 3), ('user_inactive_lock_days', 1),
    ('session_max_active_count_per_user', 2), ('session_max_idle_time_minutes', 15),
    ('session_max_ui_idle_time_minutes', 10),
]


class TestRangeValidation:

    @pytest.mark.parametrize('field,value,fragment', RANGE_REJECTIONS)
    def test_out_of_range_rejected_before_any_api_call(self, field, value, fragment):
        module, api, failure = run_main(make_params(**{field: value}))
        assert str(failure) == f"Validation error: {field} {fragment} (got {value})"
        module.conn.assert_not_called()
        api.get_security_config.assert_not_called()
        api.update_security_config.assert_not_called()

    @pytest.mark.parametrize('field,value', RANGE_BOUNDARIES)
    def test_boundary_values_accepted(self, field, value):
        # a cluster where no setting sits on a boundary, so each boundary value is a real change
        current = {k: ('200' if v.isdigit() else v) for k, v in SAMPLE_SECURITY_CONFIG.items()}
        current.update(passwordMaxTotalCharCount='256', sessionMaxUIIdleTimeMinutes='12')
        _module, api, failure = run_main(make_params(**{field: value}), current=current)
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_range_checks_cover_14_fields(self):
        assert len(sc.RANGE_LIMITS) == 14

    def test_user_agreement_text_over_5000_rejected(self):
        module, api, failure = run_main(make_params(user_agreement_text='x' * 6000))
        assert str(failure) == "Validation error: user_agreement_text must be <= 5000 characters (got 6000)"
        module.conn.assert_not_called()

    def test_user_agreement_text_at_5000_accepted(self):
        _module, api, failure = run_main(make_params(user_agreement_text='x' * 5000))
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_first_violation_is_reported_for_multiple_bad_values(self):
        _module, _api, failure = run_main(make_params(password_min_total_char_count=5, user_max_login_attempts=1))
        assert str(failure).startswith('Validation error: password_min_total_char_count')

    def test_no_range_limit_on_max_length_or_session_life_time(self):
        _module, api, failure = run_main(make_params(password_max_total_char_count=100, session_max_life_time_minutes=1))
        assert failure is None


class TestCrossFieldValidation:

    def test_min_length_above_max_length_when_changing_max(self):
        module, api, failure = run_main(make_params(password_max_total_char_count=5))
        assert str(failure) == ("Validation error: password_min_total_char_count (8) must not exceed "
                                "password_max_total_char_count (5)")
        api.get_security_config.assert_called_once()
        api.update_security_config.assert_not_called()

    def test_min_length_above_max_length_when_changing_min(self):
        current = dict(SAMPLE_SECURITY_CONFIG, passwordMaxTotalCharCount='20')
        _module, api, failure = run_main(make_params(password_min_total_char_count=40), current=current)
        assert str(failure) == ("Validation error: password_min_total_char_count (40) must not exceed "
                                "password_max_total_char_count (20)")
        api.update_security_config.assert_not_called()

    def test_min_and_max_length_changed_together_and_valid(self):
        _module, api, failure = run_main(make_params(password_min_total_char_count=20, password_max_total_char_count=30))
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_min_equal_to_max_is_valid(self):
        _module, _api, failure = run_main(make_params(password_min_total_char_count=12, password_max_total_char_count=12))
        assert failure is None

    def test_ui_idle_above_session_idle_when_changing_ui_idle(self):
        _module, api, failure = run_main(make_params(session_max_ui_idle_time_minutes=20))
        assert str(failure) == ("Validation error: session_max_ui_idle_time_minutes (20) must not exceed "
                                "session_max_idle_time_minutes (15)")
        api.update_security_config.assert_not_called()

    def test_ui_idle_above_session_idle_when_changing_session_idle(self):
        current = dict(SAMPLE_SECURITY_CONFIG, sessionMaxUIIdleTimeMinutes='30', sessionMaxIdleTimeMinutes='30')
        _module, _api, failure = run_main(make_params(session_max_idle_time_minutes=15), current=current)
        assert str(failure) == ("Validation error: session_max_ui_idle_time_minutes (30) must not exceed "
                                "session_max_idle_time_minutes (15)")

    def test_both_idle_fields_changed_together_and_valid(self):
        _module, api, failure = run_main(make_params(session_max_idle_time_minutes=30, session_max_ui_idle_time_minutes=25))
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_character_type_minimums_are_not_summed_against_total(self):
        # The server and portal accept this (tested on ObjectScale 4.3 and 4.4); the module must not reject it.
        _module, api, failure = run_main(make_params(
            password_min_total_char_count=8, password_min_uppercase_char_count=5,
            password_min_lowercase_char_count=5, password_min_numeric_char_count=5,
            password_min_special_char_count=5))
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_cross_field_check_skipped_when_unrelated_fields_supplied(self):
        # current state is already inconsistent; unrelated updates must not be blocked on it
        current = dict(SAMPLE_SECURITY_CONFIG, passwordMaxTotalCharCount='5')
        _module, api, failure = run_main(make_params(user_max_login_attempts=5), current=current)
        assert failure is None
        api.update_security_config.assert_called_once()

    def test_missing_current_values_do_not_break_validation(self):
        _module, api, failure = run_main(make_params(password_max_total_char_count=5), current={})
        assert failure is None
        api.update_security_config.assert_called_once()


def put_body(api):
    return api.update_security_config.call_args[0][0]


def result_of(module):
    return module.exit_json.call_args.kwargs


class TestIdempotency:

    def test_identical_values_report_changed_false_and_send_no_put(self):
        module, api, failure = run_main(make_params(
            password_min_total_char_count=8, session_max_idle_time_minutes=15, user_max_login_attempts=3))
        assert failure is None
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_no_change_returns_current_state_without_extra_get(self):
        module, api, _failure = run_main(make_params(password_min_total_char_count=8))
        api.get_security_config.assert_called_once()
        config = result_of(module)['security_config']
        assert config['password_policy']['password_min_total_char_count'] == 8

    def test_bool_normalization_false_string_equals_false(self):
        module, api, _failure = run_main(make_params(password_rules_enabled=False))
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_bool_normalization_detects_true_vs_false(self):
        _module, api, _failure = run_main(make_params(password_rules_enabled=True))
        assert put_body(api) == {'passwordRulesEnabled': 'true'}

    def test_int_normalization_string_equals_int(self):
        current = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12')
        module, api, _failure = run_main(make_params(password_min_total_char_count=12), current=current)
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_unequal_int_is_detected(self):
        _module, api, _failure = run_main(make_params(password_min_total_char_count=12))
        assert put_body(api) == {'passwordMinTotalCharCount': '12'}

    def test_empty_user_agreement_matches_empty_current(self):
        module, api, _failure = run_main(make_params(user_agreement_text=''))
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_unsupplied_settings_are_ignored_in_comparison(self):
        # the cluster differs from defaults everywhere except the one supplied setting
        current = {k: ('99' if v.isdigit() else v) for k, v in SAMPLE_SECURITY_CONFIG.items()}
        current['sessionMaxIdleTimeMinutes'] = '15'
        module, api, _failure = run_main(make_params(session_max_idle_time_minutes=15), current=current)
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_second_identical_run_is_not_changed(self):
        params = dict(password_rules_enabled=True, password_min_total_char_count=12, session_max_idle_time_minutes=30)
        confirmed = dict(SAMPLE_SECURITY_CONFIG, passwordRulesEnabled='true', passwordMinTotalCharCount='12',
                         sessionMaxIdleTimeMinutes='30', sessionMaxUIIdleTimeMinutes='15')
        first, first_api, _failure = run_main(make_params(**params), confirmed=confirmed)
        assert result_of(first)['changed'] is True
        second, second_api, _failure = run_main(make_params(**params), current=confirmed)
        assert result_of(second)['changed'] is False
        second_api.update_security_config.assert_not_called()

    def test_unchanged_value_does_not_trigger_cross_field_failure_on_existing_inconsistency(self):
        current = dict(SAMPLE_SECURITY_CONFIG, passwordMaxTotalCharCount='5')
        module, api, failure = run_main(make_params(password_max_total_char_count=5), current=current)
        assert failure is None
        assert result_of(module)['changed'] is False


class TestPartialUpdate:

    def test_only_changed_field_is_sent_when_others_match(self):
        _module, api, _failure = run_main(make_params(
            password_min_total_char_count=12, password_max_total_char_count=256, user_max_login_attempts=3))
        assert put_body(api) == {'passwordMinTotalCharCount': '12'}

    def test_fields_from_different_categories_send_only_changed(self):
        _module, api, _failure = run_main(make_params(
            password_min_total_char_count=12, session_max_idle_time_minutes=30,
            user_agreement_text='Authorized use only', user_max_login_attempts=3))
        assert put_body(api) == {
            'passwordMinTotalCharCount': '12', 'sessionMaxIdleTimeMinutes': '30',
            'userAgreementText': 'Authorized use only'}
        assert len(put_body(api)) == 3

    def test_false_value_that_differs_is_sent(self):
        current = dict(SAMPLE_SECURITY_CONFIG, passwordRulesEnabled='true')
        _module, api, _failure = run_main(make_params(password_rules_enabled=False), current=current)
        assert put_body(api) == {'passwordRulesEnabled': 'false'}


class TestConfirmedState:

    CONFIRMED = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12')

    def test_get_follows_successful_put_and_returns_confirmed_state(self):
        module, api, failure = run_main(make_params(password_min_total_char_count=12), confirmed=self.CONFIRMED)
        assert failure is None
        assert api.get_security_config.call_count == 2
        kwargs = result_of(module)
        assert kwargs['changed'] is True
        assert kwargs['security_config']['password_policy']['password_min_total_char_count'] == 12

    def test_returned_state_is_grouped_into_four_categories_with_native_types(self):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=12), confirmed=self.CONFIRMED)
        config = result_of(module)['security_config']
        assert list(config) == ['password_policy', 'account_lockout', 'session_management', 'user_agreement']
        assert {k: len(v) for k, v in config.items()} == {
            'password_policy': 11, 'account_lockout': 2, 'session_management': 4, 'user_agreement': 1}
        assert config['password_policy']['password_rules_enabled'] is False
        assert config['session_management']['session_max_idle_time_minutes'] == 15
        assert config['user_agreement']['user_agreement_text'] == ''
        assert 'passwordMinTotalCharCount' not in str(config)

    def test_no_get_follows_a_skipped_put(self):
        _module, api, _failure = run_main(make_params(password_min_total_char_count=8))
        api.get_security_config.assert_called_once()

    def test_failed_confirmation_get_reports_failure_but_marks_changed(self):
        module, api, failure = run_main(make_params(password_min_total_char_count=12))
        api.get_security_config.side_effect = [dict(SAMPLE_SECURITY_CONFIG), ValueError('Unexpected security config response')]
        # re-run with the prepared side effect
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection'), \
                patch(f'{MODULE}.SecurityConfigApi', return_value=api):
            with pytest.raises(FailJson) as exc:
                sc.main()
        assert 'were updated' in str(exc.value) and 'Unexpected security config response' in str(exc.value)
        assert exc.value.kwargs['changed'] is True


def forbidden():
    return ForbiddenException(status=403, reason='Forbidden', body='{"description": "Forbidden"}')


class TestErrorHandling:

    def test_403_on_session_settings(self):
        _module, _api, failure = run_main(make_params(session_max_idle_time_minutes=30), api_error=forbidden())
        assert str(failure) == "Updating session settings requires System Administrator role"

    def test_403_on_mixed_password_and_session_settings(self):
        _module, _api, failure = run_main(make_params(
            password_min_total_char_count=12, session_max_idle_time_minutes=30), api_error=forbidden())
        assert str(failure) == ("Updating session settings requires System Administrator role. "
                                "Security Administrator can only modify password policy settings.")

    def test_403_on_user_agreement_only(self):
        _module, _api, failure = run_main(make_params(user_agreement_text='banner'), api_error=forbidden())
        assert str(failure) == "Updating the user agreement requires System Administrator role"

    def test_403_on_session_and_user_agreement(self):
        _module, _api, failure = run_main(make_params(
            session_max_idle_time_minutes=30, user_agreement_text='banner'), api_error=forbidden())
        assert str(failure) == "Updating session settings and the user agreement requires System Administrator role"

    def test_403_on_password_settings(self):
        _module, _api, failure = run_main(make_params(password_min_total_char_count=12), api_error=forbidden())
        assert str(failure) == ("Updating password policy settings requires "
                                "System Administrator or Security Administrator role")

    def test_403_on_account_lockout_settings(self):
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=forbidden())
        assert str(failure) == ("Updating account lockout settings requires "
                                "System Administrator or Security Administrator role")

    def test_403_on_lockout_plus_session_is_treated_as_mixed(self):
        _module, _api, failure = run_main(make_params(
            user_max_login_attempts=5, session_max_idle_time_minutes=30), api_error=forbidden())
        assert str(failure).endswith("Security Administrator can only modify password policy settings.")

    def test_403_message_covers_only_changed_categories(self):
        # session value matches the cluster, so only the password change is being attempted
        _module, _api, failure = run_main(make_params(
            password_min_total_char_count=12, session_max_idle_time_minutes=15), api_error=forbidden())
        assert str(failure) == ("Updating password policy settings requires "
                                "System Administrator or Security Administrator role")

    def test_password_only_update_succeeds_for_security_administrator(self):
        module, api, failure = run_main(make_params(password_min_total_char_count=12),
                                        confirmed=dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12'))
        assert failure is None
        assert result_of(module)['changed'] is True

    def test_server_json_validation_error_is_parsed(self):
        error = BadRequestException(status=400, reason='Bad Request',
                                    body='{"description": "Token idle UI time cannot be greater than token idle time."}')
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=error)
        assert str(failure) == ("Failed to update the security settings: "
                                "Token idle UI time cannot be greater than token idle time.")

    def test_server_xml_validation_error_is_parsed(self):
        error = BadRequestException(
            status=400, reason='Bad Request',
            body='<error><code>1013</code><description>Bad request body</description>'
                 '<details>Maximum number of characters in password can not be less than minimum password length</details></error>')
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=error)
        assert str(failure) == ("Failed to update the security settings: Bad request body: "
                                "Maximum number of characters in password can not be less than minimum password length")

    def test_other_api_error_reports_server_message(self):
        error = ServiceException(status=500, reason='Server Error', body='{"description": "Internal failure"}')
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=error)
        assert str(failure) == "Failed to update the security settings: Internal failure"

    def test_connection_failure_message(self):
        module = MagicMock()
        module.params = make_params(user_max_login_attempts=5, objectscale_host='192.0.2.9', objectscale_port=4443,
                                    objectscale_password='dummy-test-pw')
        module.fail_json.side_effect = raise_failure
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=OSError('Connection timed out')):
            with pytest.raises(FailJson) as exc:
                sc.main()
        assert str(exc.value) == "Failed to connect to ObjectScale at 192.0.2.9:4443: Connection timed out"
        assert 'dummy-test-pw' not in str(exc.value)

    def test_transport_error_while_reading_is_a_connection_failure(self):
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), get_error=OSError('Connection reset'))
        assert str(failure) == f"Failed to connect to ObjectScale at {BASE_PARAMS['objectscale_host']}:4443: Connection reset"

    def test_api_error_while_reading_is_reported_as_read_failure(self):
        error = ForbiddenException(status=403, reason='Forbidden', body='{"description": "Access denied"}')
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), get_error=error)
        assert str(failure) == "Failed to read the current security settings: Access denied"

    def test_transport_error_during_update_is_a_connection_failure(self):
        _module, _api, failure = run_main(make_params(user_max_login_attempts=5), api_error=OSError('Broken pipe'))
        assert str(failure).startswith("Failed to connect to ObjectScale at ")
        assert str(failure).endswith(": Broken pipe")


class TestCheckMode:

    def test_changes_detected_reports_changed_true_and_sends_no_put(self):
        module, api, failure = run_main(make_params(password_min_total_char_count=12), check_mode=True)
        assert failure is None
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is True

    def test_no_post_update_get_in_check_mode(self):
        _module, api, _failure = run_main(make_params(password_min_total_char_count=12), check_mode=True)
        api.get_security_config.assert_called_once()

    def test_no_changes_reports_changed_false(self):
        module, api, _failure = run_main(make_params(password_min_total_char_count=8), check_mode=True)
        api.update_security_config.assert_not_called()
        assert result_of(module)['changed'] is False

    def test_check_mode_returns_the_state_that_would_result(self):
        module, _api, _failure = run_main(
            make_params(password_min_total_char_count=12, session_max_idle_time_minutes=30), check_mode=True)
        config = result_of(module)['security_config']
        assert config['password_policy']['password_min_total_char_count'] == 12
        assert config['session_management']['session_max_idle_time_minutes'] == 30
        assert config['account_lockout']['user_max_login_attempts'] == 3

    def test_check_mode_unreachable_api_fails_with_connection_error(self):
        _module, api, failure = run_main(make_params(password_min_total_char_count=12), check_mode=True,
                                         get_error=OSError('No route to host'))
        assert str(failure) == f"Failed to connect to ObjectScale at {BASE_PARAMS['objectscale_host']}:4443: No route to host"
        api.update_security_config.assert_not_called()

    def test_check_mode_connection_failure_on_login(self):
        module = MagicMock()
        module.params = make_params(password_min_total_char_count=12, objectscale_host='192.0.2.9')
        module.check_mode = True
        module._diff = False
        module.fail_json.side_effect = raise_failure
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection', side_effect=OSError('Connection timed out')):
            with pytest.raises(FailJson) as exc:
                sc.main()
        assert str(exc.value) == "Failed to connect to ObjectScale at 192.0.2.9:4443: Connection timed out"

    def test_validation_still_applies_in_check_mode(self):
        _module, _api, failure = run_main(make_params(password_min_total_char_count=5), check_mode=True)
        assert str(failure) == "Validation error: password_min_total_char_count must be >= 8 (got 5)"
        _module, _api, failure = run_main(make_params(password_max_total_char_count=5), check_mode=True)
        assert str(failure).startswith("Validation error: password_min_total_char_count (8) must not exceed")


class TestDiffMode:

    def test_two_changed_fields_are_grouped_by_category(self):
        module, _api, _failure = run_main(make_params(
            password_min_total_char_count=12, session_max_idle_time_minutes=30), diff=True)
        assert result_of(module)['diff'] == {
            'before': {'password_policy': {'password_min_total_char_count': 8},
                       'session_management': {'session_max_idle_time_minutes': 15}},
            'after': {'password_policy': {'password_min_total_char_count': 12},
                      'session_management': {'session_max_idle_time_minutes': 30}}}

    def test_diff_contains_only_changed_fields(self):
        module, _api, _failure = run_main(make_params(
            password_min_total_char_count=12, session_max_idle_time_minutes=30, user_max_login_attempts=3), diff=True)
        diff = result_of(module)['diff']
        assert set(diff['before']) == {'password_policy', 'session_management'}
        assert 'account_lockout' not in diff['before'] and 'account_lockout' not in diff['after']

    def test_empty_categories_are_omitted(self):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=12), diff=True)
        diff = result_of(module)['diff']
        assert list(diff['before']) == ['password_policy'] and list(diff['after']) == ['password_policy']

    def test_no_change_attaches_no_diff(self):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=8), diff=True)
        assert result_of(module)['changed'] is False
        assert 'diff' not in result_of(module)

    def test_diff_not_attached_when_diff_mode_is_off(self):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=12), diff=False)
        assert result_of(module)['changed'] is True
        assert 'diff' not in result_of(module)

    def test_check_mode_with_diff_attaches_diff_and_sends_no_put(self):
        module, api, _failure = run_main(make_params(password_min_total_char_count=12), check_mode=True, diff=True)
        api.update_security_config.assert_not_called()
        assert result_of(module)['diff']['after'] == {'password_policy': {'password_min_total_char_count': 12}}

    def test_diff_with_real_update_uses_old_and_new_values(self):
        confirmed = dict(SAMPLE_SECURITY_CONFIG, passwordRulesEnabled='true')
        module, api, _failure = run_main(make_params(password_rules_enabled=True), confirmed=confirmed, diff=True)
        api.update_security_config.assert_called_once()
        assert result_of(module)['diff'] == {'before': {'password_policy': {'password_rules_enabled': False}},
                                             'after': {'password_policy': {'password_rules_enabled': True}}}


class FakeClock:
    """Deterministic replacement for time.monotonic/time.sleep: sleeping advances the clock."""

    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def run_with_lag(read_sequence, changes_params):
    """Runs main() with GET results ``read_sequence``: the first is the current state, the rest follow the update."""
    module = MagicMock()
    module.params = changes_params
    module.check_mode = False
    module._diff = False
    module.fail_json.side_effect = raise_failure
    module.exit_json.side_effect = raise_exit
    api = MagicMock()
    reads = iter(read_sequence)
    last = {}

    def get():
        last['value'] = next(reads, last.get('value'))
        return dict(last['value'])

    api.get_security_config.side_effect = get
    clock = FakeClock()
    result = failure = None
    with patch(f'{MODULE}.AnsibleModule', return_value=module), \
            patch(f'{MODULE}.utils.get_objectscale_connection'), \
            patch(f'{MODULE}.SecurityConfigApi', return_value=api), \
            patch(f'{MODULE}.sleep', clock.sleep), patch(f'{MODULE}.monotonic', clock.monotonic):
        try:
            sc.main()
        except ExitJson as e:
            result = e.args[0]
        except FailJson as e:
            failure = e
    return module, api, clock, result, failure


class TestReadBackLag:
    """ObjectScale can take a moment to reflect an update, so the read-back waits for the new values."""

    NEW = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12', sessionMaxIdleTimeMinutes='30')
    STALE = dict(SAMPLE_SECURITY_CONFIG)
    HALF = dict(SAMPLE_SECURITY_CONFIG, passwordMinTotalCharCount='12')

    def params(self):
        return make_params(password_min_total_char_count=12, session_max_idle_time_minutes=30)

    def test_waits_until_every_written_value_is_visible(self):
        module, api, clock, result, failure = run_with_lag(
            [SAMPLE_SECURITY_CONFIG, self.STALE, self.HALF, self.NEW], self.params())
        assert failure is None
        assert api.get_security_config.call_count == 4
        assert len(clock.sleeps) == 2
        config = result['security_config']
        assert config['password_policy']['password_min_total_char_count'] == 12
        assert config['session_management']['session_max_idle_time_minutes'] == 30
        module.warn.assert_not_called()

    def test_no_waiting_when_the_first_read_is_already_correct(self):
        _module, api, clock, _result, _failure = run_with_lag([SAMPLE_SECURITY_CONFIG, self.NEW], self.params())
        assert api.get_security_config.call_count == 2
        assert clock.sleeps == []

    def test_gives_up_after_the_timeout_and_warns(self):
        module, api, clock, result, failure = run_with_lag([SAMPLE_SECURITY_CONFIG, self.STALE], self.params())
        assert failure is None
        assert result['changed'] is True
        assert sum(clock.sleeps) >= sc.CONFIRM_TIMEOUT_SECONDS
        assert api.get_security_config.call_count > 3
        module.warn.assert_called_once()
        assert 'password_min_total_char_count' in module.warn.call_args[0][0]
        assert result['security_config']['password_policy']['password_min_total_char_count'] == 8

    def test_wait_is_bounded(self):
        _module, api, clock, _result, _failure = run_with_lag([SAMPLE_SECURITY_CONFIG, self.STALE], self.params())
        assert sum(clock.sleeps) <= sc.CONFIRM_TIMEOUT_SECONDS + sc.CONFIRM_INTERVAL_SECONDS
        assert api.get_security_config.call_count <= 2 + int(sc.CONFIRM_TIMEOUT_SECONDS / sc.CONFIRM_INTERVAL_SECONDS) + 1

    def test_read_error_while_waiting_is_still_reported(self):
        module = MagicMock()
        module.params = self.params()
        module.check_mode = False
        module._diff = False
        module.fail_json.side_effect = raise_failure
        api = MagicMock()
        api.get_security_config.side_effect = [dict(SAMPLE_SECURITY_CONFIG), dict(self.STALE), OSError('Connection reset')]
        with patch(f'{MODULE}.AnsibleModule', return_value=module), \
                patch(f'{MODULE}.utils.get_objectscale_connection'), \
                patch(f'{MODULE}.SecurityConfigApi', return_value=api), patch(f'{MODULE}.sleep'):
            with pytest.raises(FailJson) as exc:
                sc.main()
        assert 'were updated' in str(exc.value) and 'Connection reset' in str(exc.value)
        assert exc.value.kwargs['changed'] is True


class TestTimeout:

    def test_the_timeout_option_limits_the_login_and_the_requests(self, socket_timeout):
        module, _api, failure = run_main(make_params(password_min_total_char_count=12, timeout=7))
        assert failure is None
        socket_timeout.assert_called_once_with(7)
        module.api_cls.assert_called_once_with(module.conn.return_value, timeout=7)

    def test_default_timeout_is_30_seconds(self, socket_timeout):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=12))
        socket_timeout.assert_called_once_with(30)
        module.api_cls.assert_called_once_with(module.conn.return_value, timeout=30)

    @pytest.mark.parametrize('timeout', [0, -5])
    def test_timeout_below_one_is_rejected_before_any_connection(self, socket_timeout, timeout):
        module, api, failure = run_main(make_params(password_min_total_char_count=12, timeout=timeout))
        assert str(failure) == f"Validation error: timeout must be >= 1 (got {timeout})"
        socket_timeout.assert_not_called()
        module.conn.assert_not_called()
        api.get_security_config.assert_not_called()

    def test_timeout_is_applied_in_check_mode_too(self, socket_timeout):
        module, _api, _failure = run_main(make_params(password_min_total_char_count=12, timeout=9), check_mode=True)
        socket_timeout.assert_called_once_with(9)
        module.api_cls.assert_called_once_with(ANY, timeout=9)


class TestTiming:
    """The timing of the steps is returned on success and never on failure."""

    TIMING = {'login_seconds': 0.8, 'get_seconds': 0.7, 'module_seconds': 1.6}

    def run_with_timing(self, **kwargs):
        with patch(f'{MODULE}.build_timing', return_value=self.TIMING) as build:
            module, api, failure = run_main(**kwargs)
        return module, api, failure, build

    def test_returned_when_nothing_needs_to_change(self):
        module, api, failure, build = self.run_with_timing(
            params=make_params(password_min_total_char_count=8))
        assert failure is None
        assert module.exit_json.call_args.kwargs['changed'] is False
        assert module.exit_json.call_args.kwargs['timing'] == self.TIMING
        build.assert_called_once_with(api, ANY, ANY)

    def test_returned_in_check_mode(self):
        module, _api, failure, _build = self.run_with_timing(
            params=make_params(password_min_total_char_count=12), check_mode=True)
        assert failure is None
        assert module.exit_json.call_args.kwargs['timing'] == self.TIMING

    def test_returned_after_an_update(self):
        module, _api, failure, _build = self.run_with_timing(
            params=make_params(password_min_total_char_count=12))
        assert failure is None
        assert module.exit_json.call_args.kwargs['changed'] is True
        assert module.exit_json.call_args.kwargs['timing'] == self.TIMING

    def test_login_and_start_times_are_passed_as_numbers(self):
        _module, _api, _failure, build = self.run_with_timing(
            params=make_params(password_min_total_char_count=12))
        _api_arg, login_seconds, started = build.call_args.args
        assert login_seconds >= 0 and started > 0

    def test_not_returned_on_failure(self):
        module, _api, failure, build = self.run_with_timing(
            params=make_params(password_min_total_char_count=12), get_error=RuntimeError('down'))
        assert failure is not None
        assert 'timing' not in module.fail_json.call_args.kwargs
        build.assert_not_called()
