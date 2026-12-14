# -*- coding: utf-8 -*-
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright (c) 2026 Dell Inc., or its subsidiaries. All rights reserved.
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for the notification_target_info module."""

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
)
from ansible_collections.dellemc.objectscale.plugins.modules import notification_target_info as nti  # noqa: E402

CONNECTION_KEYS = ('objectscale_host', 'objectscale_port', 'objectscale_username',
                   'objectscale_password', 'validate_certs', 'timeout')
QUERY_KEYS = ('name', 'namespace', 'prefix', 'limit', 'marker')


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
    with patch('socket.setdefaulttimeout') as mocked:
        yield mocked


def make_params(**overrides):
    params = {k: BASE_PARAMS[k] for k in CONNECTION_KEYS}
    params.update({k: None for k in QUERY_KEYS})
    params['namespace'] = 'production'
    params.update(overrides)
    return params


def run_main(params, single=None, list_result=None, error=None):
    """Runs main() with a mocked module and WebhookApi.

    ``single`` is what get_webhook_target() returns (used when params['name'] is set).
    ``list_result`` is what list_webhook_targets() returns (defaults to no items, no token).
    Returns (module, api, result).
    """
    module = MagicMock()
    module.params = params
    module.check_mode = False
    module.fail_json.side_effect = raise_failure
    module.exit_json.side_effect = raise_exit
    api = MagicMock()
    if error is not None:
        api.get_webhook_target.side_effect = error
        api.list_webhook_targets.side_effect = error
    else:
        api.get_webhook_target.return_value = single
        api.list_webhook_targets.return_value = list_result or {'items': [], 'resume_token': None}
    api.timing.return_value = {}

    with patch(f'{nti.__name__}.AnsibleModule', return_value=module), \
         patch(f'{nti.__name__}.utils.get_objectscale_connection', return_value=MagicMock()), \
         patch(f'{nti.__name__}.WebhookApi', return_value=api):
        try:
            nti.main()
        except (FailJson, ExitJson) as result:
            return module, api, result
    raise AssertionError("main() did not call fail_json or exit_json")


# --- single lookup ---

def test_query_single_target_found():
    params = make_params(name='pagerdutyalerts')
    _module, api, result = run_main(params, single=dict(SAMPLE_WEBHOOK_TARGET))
    assert isinstance(result, ExitJson)
    assert result.kwargs['changed'] is False
    targets = result.kwargs['notification_targets']
    assert len(targets) == 1
    assert targets[0]['name'] == 'pagerdutyalerts'
    assert 'auth_token' not in targets[0] and 'ca_certificate' not in targets[0]
    api.list_webhook_targets.assert_not_called()


def test_query_single_target_not_found_returns_empty_list():
    params = make_params(name='nonexistent')
    _module, _api, result = run_main(params, single=None)
    assert result.kwargs['notification_targets'] == []
    assert result.kwargs['changed'] is False


def test_query_single_target_ignores_prefix_and_limit():
    params = make_params(name='pagerdutyalerts', prefix='pager', limit=5)
    _module, api, _result = run_main(params, single=dict(SAMPLE_WEBHOOK_TARGET))
    api.list_webhook_targets.assert_not_called()
    api.get_webhook_target.assert_called_once_with('pagerdutyalerts', 'production')


# --- list ---

def test_list_all_targets_in_namespace():
    params = make_params()
    targets = [dict(SAMPLE_WEBHOOK_TARGET), dict(SAMPLE_WEBHOOK_TARGET, name='b', id='urn:osc:webhook::production:b')]
    _module, api, result = run_main(params, list_result={'items': targets, 'resume_token': None})
    assert result.kwargs['changed'] is False
    assert len(result.kwargs['notification_targets']) == 2
    assert 'resume_token' not in result.kwargs
    api.list_webhook_targets.assert_called_once_with('production', limit=None, prefix=None, marker=None)


def test_list_with_pagination_returns_resume_token():
    params = make_params(limit=2)
    _module, api, result = run_main(params, list_result={'items': [dict(SAMPLE_WEBHOOK_TARGET)], 'resume_token': 'abc123'})
    assert result.kwargs['resume_token'] == 'abc123'
    api.list_webhook_targets.assert_called_once_with('production', limit=2, prefix=None, marker=None)


def test_list_last_page_omits_resume_token():
    params = make_params(limit=2, marker='abc123')
    _module, api, result = run_main(params, list_result={'items': [], 'resume_token': None})
    assert 'resume_token' not in result.kwargs
    api.list_webhook_targets.assert_called_once_with('production', limit=2, prefix=None, marker='abc123')


def test_list_with_prefix_filter():
    params = make_params(prefix='pagerduty')
    _module, api, _result = run_main(params, list_result={'items': [dict(SAMPLE_WEBHOOK_TARGET)], 'resume_token': None})
    api.list_webhook_targets.assert_called_once_with('production', limit=None, prefix='pagerduty', marker=None)


def test_list_sanitizes_every_target():
    targets = [dict(SAMPLE_WEBHOOK_TARGET, auth_token='secret')]
    params = make_params()
    _module, _api, result = run_main(params, list_result={'items': targets, 'resume_token': None})
    returned = result.kwargs['notification_targets'][0]
    assert 'auth_token' not in returned
    assert returned['auth_token_set'] is True


# --- errors ---

def test_insufficient_permissions_on_list():
    params = make_params()
    error = ForbiddenException(status=403, body='{"details": "Insufficient permissions"}')
    _module, _api, result = run_main(params, error=error)
    assert isinstance(result, FailJson)
    assert 'Failed to query webhook notification targets' in result.msg


def test_connection_failure_is_readable():
    params = make_params()
    _module, _api, result = run_main(params, error=OSError('Connection refused'))
    assert isinstance(result, FailJson)
    assert result.msg == 'Failed to connect to ObjectScale at objectscale.example.test:4443: Connection refused'


# --- smoke ---

def test_main_is_callable():
    assert callable(nti.main)
