# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Runtime compatibility helpers for the vendored objectscale_client package."""

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from typing import Any, Dict


def ensure_client_stub_compatibility(api_client_module: Any, client_stubs_module: Any) -> None:
    """Patch generated stubs for runtime compatibility when pydantic is absent.

    In environments without pydantic, generated stubs may map SecretStr to str.
    In that case, ApiClient treats normal strings as SecretStr and calls
    get_secret_value() on them, which fails. This runtime guard keeps behavior
    compatible without modifying generated module_utils code.

    Args:
        api_client_module: The objectscale_client.api_client module, or None.
        client_stubs_module: The objectscale_client._stubs module, or None.
    """
    if api_client_module is not None:
        secret_str_cls = getattr(api_client_module, 'SecretStr', None)
        if secret_str_cls is str:
            class _CompatSecretStr(str):
                def get_secret_value(self) -> str:
                    return str(self)

            api_client_module.SecretStr = _CompatSecretStr

    if client_stubs_module is not None:
        base_model_cls = getattr(client_stubs_module, 'BaseModel', None)
        if base_model_cls is not None and not hasattr(base_model_cls, 'model_dump'):
            def _model_dump(self, *args, **kwargs):  # type: ignore[no-redef]
                data = getattr(self, '__dict__', None)
                if isinstance(data, dict):
                    return dict(data)
                return {}

            base_model_cls.model_dump = _model_dump


def build_api_payload(model_cls: Any, payload: Dict[str, Any]) -> Any:
    """Build API payload compatible with real pydantic models and stub mode.

    When generated client falls back to _stubs.BaseModel, model instances do
    not preserve fields and produce empty payloads. In that mode, pass plain
    dictionaries to the generated API client.
    """
    if model_cls is None:
        return {k: v for k, v in payload.items() if v is not None}

    base_cls = model_cls.__mro__[1] if len(model_cls.__mro__) > 1 else None
    if base_cls is not None and base_cls.__module__.endswith('objectscale_client._stubs'):
        return {k: v for k, v in payload.items() if v is not None}

    try:
        return model_cls.model_validate(payload)
    except Exception:
        return model_cls(**payload)
