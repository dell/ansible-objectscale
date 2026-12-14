# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock data and helpers for SecurityConfig module unit tests."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

SAMPLE_SECURITY_CONFIG = {
    'passwordRulesEnabled': 'false',
    'passwordMinTotalCharCount': '8',
    'passwordMaxTotalCharCount': '256',
    'passwordMinUppercaseCharCount': '1',
    'passwordMinLowercaseCharCount': '1',
    'passwordMinNumericCharCount': '1',
    'passwordMinSpecialCharCount': '1',
    'passwordMinCharChange': '3',
    'passwordExpiryDays': '60',
    'passwordMinLifeTimeHours': '24',
    'passwordHistoryCount': '5',
    'userMaxLoginAttempts': '3',
    'userInactiveLockDays': '35',
    'sessionMaxActiveCountPerUser': '100',
    'sessionMaxIdleTimeMinutes': '15',
    'sessionMaxUIIdleTimeMinutes': '15',
    'sessionMaxLifeTimeMinutes': '480',
    'userAgreementText': '',
}

SAMPLE_SECURITY_CONFIG_UPDATED = {
    'passwordRulesEnabled': 'true',
    'passwordMinTotalCharCount': '12',
    'passwordMaxTotalCharCount': '256',
    'passwordMinUppercaseCharCount': '2',
    'passwordMinLowercaseCharCount': '2',
    'passwordMinNumericCharCount': '2',
    'passwordMinSpecialCharCount': '1',
    'passwordMinCharChange': '3',
    'passwordExpiryDays': '90',
    'passwordMinLifeTimeHours': '24',
    'passwordHistoryCount': '10',
    'userMaxLoginAttempts': '5',
    'userInactiveLockDays': '90',
    'sessionMaxActiveCountPerUser': '50',
    'sessionMaxIdleTimeMinutes': '30',
    'sessionMaxUIIdleTimeMinutes': '25',
    'sessionMaxLifeTimeMinutes': '480',
    'userAgreementText': 'Test user agreement text',
}

BASE_PARAMS = dict(
    objectscale_host='objectscale.example.test',
    objectscale_port=4443,
    objectscale_username='testuser',
    objectscale_password='***',  # noqa: test-fixture placeholder
    validate_certs=False,
    timeout=30,
    password_rules_enabled=True,
    password_min_total_char_count=12,
)
