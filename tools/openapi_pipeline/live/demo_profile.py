"""Check maintainer demo credentials and scope before authentication."""

from pathlib import Path
from uuid import UUID

import yaml

from ..errors import SafetyError
from ..paths import RepoPaths
from .profile import ResolvedLiveProfile


def require_demo_profile(profile: ResolvedLiveProfile, config: object) -> None:
    """Match the private demo identity and its configured organization, till and product."""
    error = SafetyError("Demo profile does not match the configured WRITE identity")
    if not isinstance(config, dict) or not isinstance(config.get("write"), dict):
        raise error
    write = config["write"]
    read = config.get("read")
    if (
        not isinstance(read, dict)
        or not read.get("api_key")
        or read["api_key"] == profile.api_login
    ):
        raise error
    expected = {
        "api_key": profile.api_login,
        "app_id": profile.app_id,
        "client_secret": profile.client_secret,
        "organization_id": profile.organization_id,
        "terminal_group_id": profile.terminal_group_id,
        "product_id": profile.write_product_id,
        "menu_id": profile.external_menu_id,
    }
    if (
        profile.name != "write-server"
        or profile.base_url != "https://api-ru.iiko.services"
        or profile.allow_write is not True
        or profile.auth_version != "v2"
        or not profile.allowed_organization_ids
        or profile.organization_id not in profile.allowed_organization_ids
        or any(type(v) is not str or not v or write.get(k) != v for k, v in expected.items())
    ):
        raise error
    try:
        if not all(
            UUID(write[k]).int for k in ("organization_id", "terminal_group_id", "product_id")
        ):
            raise error
    except (ValueError, TypeError, AttributeError):
        raise error from None


def configured_identities(root: Path | None = None) -> object:
    config = (root or RepoPaths.discover().root).parent / "Iikocloud-manager/config.test.yml"
    try:
        return yaml.safe_load(config.read_bytes())
    except (OSError, ValueError, yaml.YAMLError):
        raise SafetyError("Cannot read the configured iiko profile identities") from None
