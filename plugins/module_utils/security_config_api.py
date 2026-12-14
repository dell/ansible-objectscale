# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""API wrapper for ObjectScale security configuration (/config-admin/security)"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import json
from time import monotonic
from typing import Any, Dict, List, Tuple

from ansible_collections.dellemc.objectscale.plugins.module_utils.api_errors import (
    api_error_message,
    permission_reason,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (
    ApiException,
)

SECURITY_CONFIG_PATH = '/config-admin/security'

# Explicit table: the API name ``sessionMaxUIIdleTimeMinutes`` has a capitalised
# "UI", so a generic snake_case <-> camelCase conversion would get it wrong.
FIELD_MAP = {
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
_API_TO_ANSIBLE = {v: k for k, v in FIELD_MAP.items()}

FIELD_TYPES = {name: int for name in FIELD_MAP}
FIELD_TYPES['password_rules_enabled'] = bool
FIELD_TYPES['user_agreement_text'] = str

CATEGORY_MAP = {
    **{name: 'password_policy' for name in FIELD_MAP if name.startswith('password_')},
    **{name: 'account_lockout' for name in FIELD_MAP if name.startswith('user_') and name != 'user_agreement_text'},
    **{name: 'session_management' for name in FIELD_MAP if name.startswith('session_')},
    'user_agreement_text': 'user_agreement',
}


def to_api_name(ansible_name: str) -> str:
    """Maps a snake_case module parameter to its camelCase API field name."""
    return FIELD_MAP[ansible_name]


def to_ansible_name(api_name: str) -> str:
    """Maps a camelCase API field name to its snake_case module parameter."""
    return _API_TO_ANSIBLE[api_name]


def convert_keys_to_api(params: Dict[str, Any]) -> Dict[str, Any]:
    """Renames every key of a module-parameter dict to the API field name."""
    return {to_api_name(k): v for k, v in params.items()}


def convert_keys_to_ansible(api_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Renames API keys to module-parameter names, dropping unknown API fields."""
    return {_API_TO_ANSIBLE[k]: v for k, v in api_dict.items() if k in _API_TO_ANSIBLE}


def normalize_config(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Converts a raw API settings dict to snake_case names and native types.

    Unknown API fields are dropped. Raises ``ValueError`` for an invalid value.
    """
    return {name: from_api_value(name, value) for name, value in convert_keys_to_ansible(raw).items()}


def group_by_category(settings: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Groups a snake_case settings dict into the 4 categories (always all 4 keys)."""
    grouped = {category: {} for category in dict.fromkeys(CATEGORY_MAP.values())}
    for name, value in settings.items():
        grouped[CATEGORY_MAP[name]][name] = value
    return grouped


ROLE_HINT = 'the System Administrator or Security Administrator role is required'


def describe_error(error: Exception, action: str, params: Dict[str, Any]) -> str:
    """Readable message for an exception raised while talking to ObjectScale.

    Authentication failures, certificate failures and "insufficient permissions" get fixed guidance
    (no response body, password or token is shown), other API errors keep the server's message,
    ``ValueError`` (unexpected response) is passed through, and anything else is treated as a
    connection failure naming the endpoint.
    """
    endpoint = f"{params.get('objectscale_host')}:{params.get('objectscale_port')}"
    text = str(error)
    if isinstance(error, ApiException):
        if getattr(error, 'status', None) == 401:
            return authentication_message(params, endpoint)
        reason = permission_reason(error)
        if reason:
            return f"{action}: {reason} ({ROLE_HINT})"
        return f"{action}: {api_error_message(error)}"
    if isinstance(error, ValueError):
        return text
    if 'login failed (HTTP 401)' in text:
        return authentication_message(params, endpoint)
    if 'CERTIFICATE_VERIFY_FAILED' in text:
        return (f"Failed to connect to ObjectScale at {endpoint}: the certificate could not be verified. "
                "Trust the cluster's CA certificate, or set validate_certs=false in test environments only.")
    return f"Failed to connect to ObjectScale at {endpoint}: {error}"


def authentication_message(params: Dict[str, Any], endpoint: str) -> str:
    return (f"Authentication failed for user {params.get('objectscale_username')} at {endpoint}: invalid or expired "
            "credentials. Check objectscale_username and objectscale_password, and whether the account is locked or expired.")


def to_api_value(value: Any) -> str:
    """Converts a native value to the string form the API expects."""
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return str(value)


def from_api_value(ansible_name: str, raw: str) -> Any:
    """Converts an API string to the native type of the given field.

    Raises ``ValueError`` if the string is not valid for the field's type.
    """
    field_type = FIELD_TYPES[ansible_name]
    if field_type is bool:
        lowered = str(raw).strip().lower()
        if lowered not in ('true', 'false'):
            raise ValueError(f"Invalid boolean value for {ansible_name}: {raw!r}")
        return lowered == 'true'
    if field_type is int:
        return int(raw)
    return raw


class SecurityConfigApi:
    """A wrapper class for the ObjectScale security configuration API.

    The endpoint is absent from the generated OpenAPI client, so requests go
    through ``ApiClient.call_api()``, which reuses the client's connection
    settings and injects the authentication token.
    """

    def __init__(self, api_client: Any, timeout: int = 30) -> None:
        """Initialize the SecurityConfigApi with an authenticated API client.

        Args:
            api_client: The authenticated ``ApiClient``.
            timeout: Seconds to wait for each request before giving up.
        """
        self.api_client = api_client
        self.timeout = timeout
        self.call_seconds: List[Tuple[str, float]] = []

    def _request(self, method: str, body: Any = None) -> Any:
        verb = method
        started = monotonic()
        try:
            return self._send(method, body)
        finally:
            self.call_seconds.append((verb, monotonic() - started))

    def _send(self, method: str, body: Any = None) -> Any:
        headers = {'Accept': 'application/json'}
        if body is not None:
            headers['Content-Type'] = 'application/json'
        method, url, headers, body, _post_params = self.api_client.param_serialize(
            method=method,
            resource_path=SECURITY_CONFIG_PATH,
            header_params=headers,
            body=body,
            auth_settings=['AuthToken'],
        )
        response = self.api_client.call_api(method, url, header_params=headers, body=body,
                                            _request_timeout=self.timeout)
        response.read()
        if not 200 <= response.status <= 299:
            text = response.data.decode('utf-8', errors='replace') if response.data else None
            raise ApiException.from_response(http_resp=response, body=text, data=None)  # pylint: disable=raising-bad-type
        return response

    def get_security_config(self) -> Dict[str, Any]:
        """Fetches the current security settings.

        Returns the flat dict of settings, unwrapped from the ``entries`` key
        (camelCase names, string values). Raises ``ValueError`` when the
        response is not the expected shape.
        """
        response = self._request('GET')
        try:
            payload = json.loads(response.data.decode('utf-8'))
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Unexpected security config response: not valid JSON ({e})")
        entries = payload.get('entries') if isinstance(payload, dict) else False
        if entries is None:
            return {}
        if not isinstance(entries, dict):
            raise ValueError("Unexpected security config response: expected an 'entries' object")
        return entries

    def update_security_config(self, settings: Dict[str, Any]) -> bool:
        """Updates the given security settings (camelCase names, string values).

        The settings are sent wrapped in ``update_entries``. Raises
        ``ApiException`` on a non-2xx response.
        """
        self._request('PUT', body={'update_entries': settings})
        return True

    def timing(self) -> Dict[str, float]:
        """Durations, in seconds, of the calls made so far.

        ``get_seconds`` is the first read and ``put_seconds`` the update. When an update was sent,
        ``readback_get_seconds`` is the last read, which confirms the new state. A key is left out when
        the call was not made.
        """
        gets = [seconds for verb, seconds in self.call_seconds if verb == 'GET']
        puts = [seconds for verb, seconds in self.call_seconds if verb == 'PUT']
        result: Dict[str, float] = {}
        if gets:
            result['get_seconds'] = round(gets[0], 2)
        if puts:
            result['put_seconds'] = round(puts[0], 2)
            if len(gets) > 1:
                result['readback_get_seconds'] = round(gets[-1], 2)
        return result


def build_timing(api: SecurityConfigApi, login_seconds: float, started: float) -> Dict[str, float]:
    """The ``timing`` value returned by the modules: login, each call, and the module total (seconds)."""
    return {'login_seconds': round(login_seconds, 2), **api.timing(), 'module_seconds': round(monotonic() - started, 2)}
