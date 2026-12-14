# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock data and helpers for notification_target module unit tests."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

SAMPLE_WEBHOOK_TARGET = {
    'id': 'urn:osc:webhook::production:pagerdutyalerts',
    'name': 'pagerdutyalerts',
    'url': 'https://events.pagerduty.com/webhook',
    'comment': 'PagerDuty integration',
    'is_enabled': 'true',
    'status': 'ENABLED',
    'pre_backoff_retries': '3',
    'backoff_retries': '5',
}

SAMPLE_WEBHOOK_TARGET_UPDATED = {
    'id': 'urn:osc:webhook::production:pagerdutyalerts',
    'name': 'pagerdutyalerts',
    'url': 'https://events.pagerduty.com/webhook/v2',
    'comment': 'Updated PagerDuty integration',
    'is_enabled': 'true',
    'status': 'ENABLED',
    'pre_backoff_retries': '7',
    'backoff_retries': '5',
}

BASE_PARAMS = dict(
    objectscale_host='objectscale.example.test',
    objectscale_port=4443,
    objectscale_username='testuser',
    objectscale_password='***',  # noqa: test-fixture placeholder
    validate_certs=False,
    timeout=30,
    name='pagerdutyalerts',
    namespace='production',
    state='present',
    url='https://events.pagerduty.com/webhook',
    auth_token=None,
    ca_certificate=None,
    pre_backoff_retries=None,
    backoff_retries=None,
    comment=None,
    is_enabled=None,
)
