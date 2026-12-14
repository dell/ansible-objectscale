# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""API wrapper for ObjectScale webhook notification targets (/rest/v1/object-webhook-targets)"""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import json
from time import monotonic
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

from ansible_collections.dellemc.objectscale.plugins.module_utils.api_errors import (
    api_error_message,
    permission_reason,
)
from ansible_collections.dellemc.objectscale.plugins.module_utils.objectscale_client.exceptions import (
    ApiException,
)

WEBHOOK_TARGETS_PATH = '/rest/v1/object-webhook-targets'

WRITE_ROLE_HINT = 'the SYSTEM_ADMIN or NAMESPACE_ADMIN role is required for webhook target write operations'
READ_ROLE_HINT = 'the SYSTEM_ADMIN, NAMESPACE_ADMIN, or SYSTEM_MONITOR role is required for webhook target read operations'

# Blind fields: never returned by GET/POST, so they are always sent when provided (Q5, R4).
BLIND_FIELDS = ('auth_token', 'ca_certificate')


def derive_urn(namespace: str, name: str) -> str:
    """Derives the webhook target URN used to address it for GET/PATCH/DELETE by {id}."""
    return f"urn:osc:webhook::{namespace}:{name}"


def sanitize_target(raw: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Converts a raw API target dict to the modules' shared return shape.

    Lives in ``module_utils`` (not in the ``notification_target`` module file) because
    ``notification_target_info.py`` also needs it: Ansible's AnsiballZ module packaging only
    bundles a module's own file plus its ``module_utils`` imports, not sibling files under
    ``plugins/modules/`` — a cross-module import from there fails with
    C(No module named ...notification_target) the moment the module actually runs (verified by
    executing C(notification_target_info) against a live array; unit tests do not catch this
    because they import the module file directly, bypassing AnsiballZ entirely).

    Drops auth_token/ca_certificate values (never trusted even if present) and replaces them with
    auth_token_set/ca_certificate_set booleans. Converts is_enabled, pre_backoff_retries and
    backoff_retries from the API's string form to native types.
    """
    if raw is None:
        return None
    result = {k: v for k, v in raw.items() if k not in BLIND_FIELDS}
    result['auth_token_set'] = bool(raw.get('auth_token'))
    result['ca_certificate_set'] = bool(raw.get('ca_certificate'))
    if 'is_enabled' in result:
        result['is_enabled'] = str(result['is_enabled']).strip().lower() == 'true'
    for field in ('pre_backoff_retries', 'backoff_retries'):
        if result.get(field) is not None:
            result[field] = int(result[field])
    return result


def authentication_message(params: Dict[str, Any], endpoint: str) -> str:
    return (f"Authentication failed for user {params.get('objectscale_username')} at {endpoint}: invalid or expired "
            "credentials. Check objectscale_username and objectscale_password, and whether the account is locked or expired.")


def describe_error(error: Exception, action: str, params: Dict[str, Any], write: bool = True) -> str:
    """Readable message for an exception raised while talking to ObjectScale.

    Authentication failures, certificate failures and "insufficient permissions" get fixed guidance
    (no response body, password or token is shown), other API errors keep the server's message,
    ``ValueError`` (unexpected response) is passed through, and anything else is treated as a
    connection failure naming the endpoint. ``write`` selects the role hint for a 403 with no
    server-provided reason (write operations need SYSTEM_ADMIN/NAMESPACE_ADMIN; reads also allow
    SYSTEM_MONITOR).
    """
    endpoint = f"{params.get('objectscale_host')}:{params.get('objectscale_port')}"
    text = str(error)
    if isinstance(error, ApiException):
        if getattr(error, 'status', None) == 401:
            return authentication_message(params, endpoint)
        if getattr(error, 'status', None) == 403:
            reason = permission_reason(error)
            hint = WRITE_ROLE_HINT if write else READ_ROLE_HINT
            if reason:
                return f"{action}: {reason} ({hint})"
            return f"{action}: Insufficient permissions ({hint})"
        return f"{action}: {api_error_message(error)}"
    if isinstance(error, ValueError):
        return text
    if 'login failed (HTTP 401)' in text:
        return authentication_message(params, endpoint)
    if 'CERTIFICATE_VERIFY_FAILED' in text:
        return (f"Failed to connect to ObjectScale at {endpoint}: the certificate could not be verified. "
                "Trust the cluster's CA certificate, or set validate_certs=false in test environments only.")
    return f"Failed to connect to ObjectScale at {endpoint}: {error}"


class WebhookApi:
    """A wrapper class for the ObjectScale webhook notification target API.

    The endpoint is absent from the generated OpenAPI client, so requests go through
    ``ApiClient.call_api()``, which reuses the client's connection settings and injects the
    authentication token (the same approach ``SecurityConfigApi`` uses for ``/config-admin/security``,
    which is also absent from the generated client).
    """

    def __init__(self, api_client: Any, timeout: int = 30) -> None:
        """Initialize the WebhookApi with an authenticated API client.

        Args:
            api_client: The authenticated ``ApiClient``.
            timeout: Seconds to wait for each request before giving up.
        """
        self.api_client = api_client
        self.timeout = timeout
        self.call_seconds: List[Tuple[str, float]] = []

    def _request(self, method: str, resource_path: str, body: Any = None, namespace: Optional[str] = None,
                 query_params: Optional[Dict[str, Any]] = None) -> Any:
        started = monotonic()
        try:
            return self._send(method, resource_path, body=body, namespace=namespace, query_params=query_params)
        finally:
            self.call_seconds.append((method, monotonic() - started))

    def _send(self, method: str, resource_path: str, body: Any = None, namespace: Optional[str] = None,
              query_params: Optional[Dict[str, Any]] = None) -> Any:
        headers = {'Accept': 'application/json'}
        if namespace is not None:
            headers['x-emc-namespace'] = namespace
        if body is not None:
            headers['Content-Type'] = 'application/json'
        method, url, headers, body, _post_params = self.api_client.param_serialize(
            method=method,
            resource_path=resource_path,
            header_params=headers,
            query_params=query_params,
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

    def _parse_json(self, response: Any) -> Optional[Dict[str, Any]]:
        """Parses a response body as JSON. Returns ``None`` for an empty body (e.g. 204)."""
        if not response.data:
            return None
        try:
            return json.loads(response.data.decode('utf-8'))
        except (ValueError, AttributeError) as e:
            raise ValueError(f"Unexpected webhook target response: not valid JSON ({e})")

    def create_webhook_target(self, payload: Dict[str, Any], namespace: str) -> Optional[Dict[str, Any]]:
        """Creates a webhook target via POST. Raises ``ApiException`` on a non-2xx response."""
        response = self._request('POST', WEBHOOK_TARGETS_PATH, body=payload, namespace=namespace)
        return self._parse_json(response)

    def update_webhook_target(self, urn: str, payload: Dict[str, Any], namespace: str) -> Optional[Dict[str, Any]]:
        """Updates a webhook target via PATCH, addressed by its URN. Raises ``ApiException`` on a non-2xx response."""
        path = f"{WEBHOOK_TARGETS_PATH}/{quote(urn, safe='')}"
        response = self._request('PATCH', path, body=payload, namespace=namespace)
        return self._parse_json(response)

    def delete_webhook_target(self, urn: str, namespace: str) -> bool:
        """Deletes a webhook target via DELETE, addressed by its URN. Raises ``ApiException`` on a non-2xx response."""
        self._request('DELETE', f"{WEBHOOK_TARGETS_PATH}/{quote(urn, safe='')}", namespace=namespace)
        return True

    def get_webhook_target(self, name: str, namespace: str) -> Optional[Dict[str, Any]]:
        """Fetches a single webhook target by name (via its derived URN). Returns ``None`` on a 404."""
        urn = derive_urn(namespace, name)
        path = f"{WEBHOOK_TARGETS_PATH}/{quote(urn, safe='')}"
        try:
            response = self._request('GET', path, namespace=namespace)
        except ApiException as e:
            if getattr(e, 'status', None) == 404:
                return None
            raise
        return self._parse_json(response)

    def list_webhook_targets(self, namespace: str, limit: Optional[int] = None, prefix: Optional[str] = None,
                             marker: Optional[str] = None) -> Dict[str, Any]:
        """Lists webhook targets in a namespace.

        ``prefix`` has a trailing ``*`` appended if not already present — the API rejects a bare
        prefix without the wildcard. ``marker`` (the Ansible-facing continuation token) is sent as
        the API's ``resume-token`` query parameter.

        Returns a dict with ``items`` (the list of raw target dicts) and ``resume_token`` (the
        continuation token for the next page, extracted from the nested ``pagination.resume-token``
        response field, or ``None`` on the last page).
        """
        query_params: Dict[str, Any] = {}
        if limit is not None:
            query_params['limit'] = limit
        if prefix is not None:
            query_params['prefix'] = prefix if prefix.endswith('*') else prefix + '*'
        if marker is not None:
            query_params['resume-token'] = marker
        response = self._request('GET', WEBHOOK_TARGETS_PATH, namespace=namespace, query_params=query_params or None)
        payload = self._parse_json(response) or {}
        items = payload.get('object_webhook_target')
        if items is None:
            items = payload.get('items', [])
        pagination = payload.get('pagination') or {}
        resume_token = pagination.get('resume-token')
        return {'items': items, 'resume_token': resume_token}

    def timing(self) -> Dict[str, float]:
        """Durations, in seconds, of the calls made so far.

        ``get_seconds`` is the first GET (existence check / lookup). The mutating call, if any, is
        reported under its own verb (``post_seconds``, ``patch_seconds`` or ``delete_seconds``).
        When more than one GET was made, ``readback_get_seconds`` is the last one — the
        confirmation read after a create/update. A key is left out when the call was not made.
        """
        gets = [seconds for verb, seconds in self.call_seconds if verb == 'GET']
        result: Dict[str, float] = {}
        if gets:
            result['get_seconds'] = round(gets[0], 2)
        for verb in ('POST', 'PATCH', 'DELETE'):
            matches = [seconds for v, seconds in self.call_seconds if v == verb]
            if matches:
                result[f"{verb.lower()}_seconds"] = round(matches[0], 2)
        if len(gets) > 1:
            result['readback_get_seconds'] = round(gets[-1], 2)
        return result


def build_timing(api: 'WebhookApi', login_seconds: float, started: float) -> Dict[str, float]:
    """The ``timing`` value returned by the modules: login, each call, and the module total (seconds)."""
    return {'login_seconds': round(login_seconds, 2),
            **{k: round(v, 2) for k, v in api.timing().items()},
            'module_seconds': round(monotonic() - started, 2)}
