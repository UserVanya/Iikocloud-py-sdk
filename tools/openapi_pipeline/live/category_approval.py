"""Consume the owner's bounded approval for a single first page of demo categories."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from time import time
from uuid import UUID

from ..errors import SafetyError
from .lock import LiveProcessLock, validate_private_regular_file
from .profile import ResolvedLiveProfile

CATEGORY_OPERATION = "list_nomenclature_product_categories"
CATEGORY_PATH = "/api/nomenclature/v1/category/list"
_ISSUER = object()


@dataclass(frozen=True, slots=True)
class CategoryPageWindow:
    grant_id: str
    latest_expiry: int

    def __post_init__(self) -> None:
        if (
            not isinstance(self.grant_id, str)
            or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", self.grant_id)
            or type(self.latest_expiry) is not int
        ):
            raise SafetyError("Invalid category approval window")


class CategoryPageDenied(SafetyError):
    """The single category request is outside the consumed authorization."""


class CategoryPageApproval:
    def __init__(
        self,
        issuer: object,
        lock: LiveProcessLock,
        token: object,
        profile: ResolvedLiveProfile,
        run_id: str,
        confirmed: int,
        expires: int,
    ) -> None:
        if issuer is not _ISSUER:
            raise SafetyError("Category page approval must be consumed under the live lock")
        self._lock = lock
        self._token = token
        self._profile = profile
        self._run_id = run_id
        self._confirmed = confirmed
        self._expires = expires
        self._sent = False

    @classmethod
    def consume(
        cls,
        lock: LiveProcessLock,
        profile: ResolvedLiveProfile,
        run_id: str,
        *,
        window: CategoryPageWindow,
        canonical_demo: Mapping[str, str | None],
    ) -> CategoryPageApproval:
        token = lock.capture_binding_token()
        path = lock.path.absolute()
        if path.name != "live.lock" or path.parent.name != ".state":
            raise SafetyError("Manual category read requires the shared live lock")
        if type(window) is not CategoryPageWindow:
            raise SafetyError("Manual category check requires a specific approval window")
        source = path.parent / f"category-page-{window.grant_id}.approved.json"
        try:
            demo_org = canonical_demo["organization_id"]
            if not isinstance(demo_org, str):
                raise SafetyError("The canonical demo organization is missing")
            org = UUID(profile.organization_id)
            if (
                profile.name != "write-server"
                or profile.base_url != "https://api-ru.iiko.services"
                or not org.int
                or org != UUID(demo_org)
                or org not in {UUID(item) for item in profile.allowed_organization_ids}
                or (profile.api_login, profile.app_id, profile.client_secret)
                != (
                    canonical_demo["api_key"],
                    canonical_demo["app_id"],
                    canonical_demo["client_secret"],
                )
            ):
                raise SafetyError("Manual category approval does not match the demo profile")
            expected_stat = validate_private_regular_file(source, label="Category page approval")
            fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                actual = os.fstat(stream.fileno())
                if not os.path.samestat(expected_stat, actual) or actual.st_size > 2048:
                    raise SafetyError("Invalid category page approval file")
                grant = json.loads(stream.read(2049))
            confirmed = grant.pop("confirmed_at")
            expires = grant.pop("expires_at")
            expected = {
                "profile": "write-server",
                "operation": CATEGORY_OPERATION,
                "method": "POST",
                "path": CATEGORY_PATH,
                "body": {"limit": 1, "offset": 0, "includeDeleted": False},
                "max_requests": 1,
            }
            # JSON preserves the difference between a Boolean and a numeric value.
            if json.dumps(grant, sort_keys=True) != json.dumps(expected, sort_keys=True):
                raise SafetyError("Approval is not for the exact single manual category page")
            if not (
                type(confirmed) is int
                and type(expires) is int
                and confirmed <= time() < expires
                and expires - confirmed <= 1800
                and expires <= window.latest_expiry
            ):
                raise SafetyError("Manual category approval is outside its authorized window")
            lock.assert_binding_token(token)
            # The empty, exclusive marker survives success, failure and process restart.
            spent = path.parent / f"category-page-{window.grant_id}.spent"
            fd = os.open(spent, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
        except (OSError, AttributeError, KeyError, TypeError, ValueError):
            raise SafetyError("Category approval is missing, invalid or already spent") from None
        return cls(_ISSUER, lock, token, profile, run_id, confirmed, expires)

    def check(self, profile: ResolvedLiveProfile, lock: LiveProcessLock, run_id: str) -> None:
        if (
            profile is not self._profile
            or lock is not self._lock
            or run_id != self._run_id
            or self._sent
            or not self._confirmed <= time() < self._expires
        ):
            raise CategoryPageDenied("Manual category approval is stale, spent or outside its run")
        lock.assert_binding_token(self._token)

    def begin_send(self, profile: ResolvedLiveProfile, lock: LiveProcessLock, run_id: str) -> None:
        self.check(profile, lock, run_id)
        self._sent = True
