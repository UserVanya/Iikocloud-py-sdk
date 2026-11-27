"""Verify the read-only production identity before pytest authenticates to iiko."""

from __future__ import annotations

from uuid import UUID

import pytest
import yaml

from tests.integration.read.cases import FULL_READ_PLAN
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.demo_profile import configured_identities as configured_identities
from tools.openapi_pipeline.live.demo_profile import require_demo_profile as require_demo_profile
from tools.openapi_pipeline.live.profile import ResolvedLiveProfile
from tools.openapi_pipeline.live.pytest_support import validate_live_read_plan


def require_production_read_profile(profile: ResolvedLiveProfile, config: object) -> None:
    """Check the three READ credentials, the write gate and the selected organization."""
    error_message = "Production read profile does not match the configured READ identity"
    if not isinstance(config, dict) or not isinstance(config.get("read"), dict):
        raise SafetyError(error_message)
    read = config["read"]
    try:
        organization = UUID(profile.organization_id)
        allowed = {UUID(value) for value in profile.allowed_organization_ids}
        configured_org = UUID(read.get("organization_id", profile.organization_id))
    except (ValueError, TypeError, AttributeError):
        raise SafetyError(error_message) from None
    write = config.get("write")
    if (
        profile.name != "amato"
        or profile.base_url != "https://api-ru.iiko.services"
        or profile.auth_version != "v2"
        or profile.allow_write is not False
        or not organization.int
        or organization not in allowed
        or configured_org != organization
        or not all(
            isinstance(read.get(key), str) and read[key] and read[key] == value
            for key, value in (
                ("api_key", profile.api_login),
                ("app_id", profile.app_id),
                ("client_secret", profile.client_secret),
            )
        )
        or (isinstance(write, dict) and write.get("api_key") == profile.api_login)
    ):
        raise SafetyError(error_message)


@pytest.fixture(scope="session", autouse=True)
def production_read_scope(_live_environment, request):
    return _checked_read_scope(_live_environment, request, require_production_read_profile)


@pytest.fixture(scope="session", autouse=True)
def demo_read_scope(_live_environment, request):
    return _checked_read_scope(_live_environment, request, require_demo_profile)


def _checked_read_scope(_live_environment, request, verify):
    """Run under the project lock, before the fixture which requests a token."""
    environment = _live_environment
    items = request.session.items
    if (
        len(items) != 1
        or items[0].get_closest_marker("live_read_smoke") is None
        or request.config.getoption("--allow-live-write")
        or request.config.getoption("--allow-audit-residue")
        or request.config.getoption("--capture-http")
    ):
        pytest.fail("Select one production read test with live_read_smoke", pytrace=False)
    try:
        verify(environment.profile, configured_identities())
    except (OSError, ValueError, yaml.YAMLError, SafetyError):
        pytest.fail("Cannot verify the configured live read identity", pytrace=False)
    if environment.state.circuit_is_open(environment.profile.fingerprint, lock=environment.lock):
        pytest.fail("The persistent rate limit circuit is open", pytrace=False)
    preflight = environment.preflight
    validate_live_read_plan(
        FULL_READ_PLAN,
        mode="full",
        selected_operation=None,
        safety=preflight.safety,
        operation_contract=preflight.operation_contract,
        catalog=preflight.catalog,
        effective_schema=preflight.effective_schema,
    )
    return environment.profile
