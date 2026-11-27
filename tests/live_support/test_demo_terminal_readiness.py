import json
from types import SimpleNamespace as NS
from uuid import UUID

import pytest

from tests.integration.read import test_demo_terminal_readiness as readiness
from tests.integration.read.test_demo_terminal_readiness import inspect_terminals, save_candidate

ORG, PINNED, ALTERNATE, PRODUCT = (UUID(int=n) for n in range(1, 5))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "case,expected",
    [
        ("online", ALTERNATE),
        ("sleeping", None),
        ("disabled", None),
        ("foreign", None),
        ("already_stopped", None),
        ("pinned_online", None),
        ("extra", None),
        ("duplicate", None),
        ("foreign_alive", None),
        ("ambiguous_alive", None),
        ("unassigned_items", None),
    ],
)
async def test_one_read_per_method_and_no_unsafe_selection(tmp_path, case, expected):
    calls = []
    org_req = [ORG]

    def row(identifier, **kw):
        return NS(id=identifier, organization_id=kw.pop("org", ORG), **kw)

    pinned = row(PINNED)
    alt = row(
        ALTERNATE, org=UUID(int=8) if case == "foreign" else ORG, is_disabled=case == "disabled"
    )
    active = [pinned] if case == "sleeping" else [pinned, alt]
    if case == "extra":
        active.append(row(UUID(int=9)))
    if case == "duplicate":
        active.append(alt)
    groups = NS(
        terminal_groups=[NS(organization_id=ORG, items=active)],
        terminal_groups_in_sleep=[NS(organization_id=ORG, items=[alt])]
        if case == "sleeping"
        else [],
    )
    health = [
        NS(organization_id=ORG, terminal_group_id=PINNED, is_alive=case == "pinned_online"),
        NS(
            organization_id=UUID(int=8) if case == "foreign_alive" else ORG,
            terminal_group_id=ALTERNATE,
            is_alive=True,
        ),
    ]
    if case == "ambiguous_alive":
        health.append(health[1])
    entries = [NS(product_id=PRODUCT)] if case == "already_stopped" else []
    stop_lists = [
        NS(terminal_group_id=PINNED, items=[]),
        NS(terminal_group_id=ALTERNATE, items=entries),
    ]
    if case == "unassigned_items":
        stop_lists.append(NS(terminal_group_id=None, items=[NS(product_id=PRODUCT)]))

    class SDK:
        profile = NS(
            name="write-server",
            organization_id=str(ORG),
            terminal_group_id=str(PINNED),
            write_product_id=str(PRODUCT),
        )

        async def call_bound_read(self, name, binding, request):
            assert name not in calls and binding.method_name == name + "_with_http_info"
            calls.append(name)
            assert request.organization_ids == org_req
            if name == "get_organizations":
                return NS(status_code=200, data=NS(organizations=[NS(id=ORG)]))
            if name == "get_terminal_groups":
                assert request.include_disabled
                return NS(status_code=200, data=groups)
            if name == "check_terminal_groups_availability":
                assert set(request.terminal_group_ids) <= {PINNED, ALTERNATE}
                return NS(status_code=200, data=NS(is_alive_status=health))
            assert name == "get_stop_lists" and request.return_size is True
            assert set(request.terminal_groups_ids) <= {PINNED, ALTERNATE}
            return NS(
                status_code=200,
                data=NS(
                    terminal_group_stop_lists=[
                        NS(
                            organization_id=ORG,
                            items=stop_lists,
                        )
                    ]
                ),
            )

    report, choice = await inspect_terminals(SDK())
    assert choice == expected
    if case == "unassigned_items":
        for state in report["groups"].values():
            assert state["eligible"] is False
            assert state["stop_list"] == "stop_list_group_ambiguous"
    assert "name_matches" not in report
    assert "name_word_matches" not in report
    assert len(calls) == len(set(calls)) and len(calls) <= 4
    encoded = json.dumps(report)
    assert all(str(value) not in encoded for value in (ORG, PINNED, ALTERNATE, PRODUCT))
    path = tmp_path / "private.json"
    if choice:
        save_candidate(path, ORG, PINNED, choice)
        assert path.stat().st_mode & 0o777 == 0o600
        assert json.loads(path.read_text())["terminal_group_id"] == str(ALTERNATE)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "target,foreign,compound,expected,words",
    [
        (PINNED, False, False, (True, True, False, 2), (True, True, False)),
        (ALTERNATE, False, False, (True, False, True, 2), (True, False, True)),
        (ALTERNATE, True, False, (True, False, False, 1), (True, False, False)),
        (ALTERNATE, False, True, (False, False, False, 2), (True, False, True)),
    ],
)
async def test_terminal_name_checks_only_verified_rows_in_the_existing_session(
    tmp_path, monkeypatch, target, foreign, compound, expected, words
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    monkeypatch.setenv("IIKO_DEMO_TERMINAL_NAME", "  STRASSE  ")
    other_org = UUID(int=9)
    rows = [
        NS(
            id=group,
            organization_id=other_org if foreign and group == ALTERNATE else ORG,
            name=("  Halle–Straße  " if compound else "  Straße  ")
            if group == target
            else "private-group-name-Strassenturm",
        )
        for group in (PINNED, ALTERNATE)
    ]
    sections = [NS(organization_id=ORG, items=rows)]
    if foreign:
        sections.append(
            NS(
                organization_id=other_org,
                items=[NS(id=PINNED, organization_id=ORG, name="Straße")],
            )
        )
    replies = {
        "get_organizations": NS(
            organizations=[NS(id=ORG, name="Haus Straße" if compound else "  Straße ")]
        ),
        "get_terminal_groups": NS(terminal_groups=sections, terminal_groups_in_sleep=[]),
        "check_terminal_groups_availability": NS(is_alive_status=[]),
        "get_stop_lists": NS(terminal_group_stop_lists=[]),
    }
    calls = []

    async def read(name, binding, request):
        calls.append(name)
        return NS(status_code=200, data=replies[name])

    profile = NS(
        name="write-server",
        organization_id=str(ORG),
        terminal_group_id=str(PINNED),
        write_product_id=str(PRODUCT),
    )
    sdk = NS(profile=profile, receipt=NS(run_id="synthetic"), call_bound_read=read)
    await readiness.test_demo_terminal_readiness(sdk, profile)
    (summary,) = tmp_path.glob("build/method-verification/demo-read/terminals-*/summary.json")
    report = json.loads(summary.read_text())
    assert calls == list(replies)
    assert report["name_matches"] == dict(
        zip(
            ("organization", "configured", "alternative", "groups_compared"), expected, strict=True
        )
    )
    assert report["name_word_matches"] == dict(
        zip(("organization", "configured", "alternative"), words, strict=True)
    )
    assert report["candidate_saved"] is False
    encoded = json.dumps(report, ensure_ascii=False).casefold()
    assert "strasse" not in encoded and "private-group-name" not in encoded
    assert all(str(value) not in encoded for value in (ORG, PINNED, ALTERNATE, other_org))
