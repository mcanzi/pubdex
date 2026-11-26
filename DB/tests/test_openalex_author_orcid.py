"""Fork addition (FORK.md): the author ORCID scope of openalex_search.

Offline: the OpenAlex filter for an ORCID iD, one query spec per iD, and how
--author-orcid, --only-person-id and --all-people resolve to iDs.
"""
from __future__ import annotations

import pytest

from people_pubs.sync import openalex_search
from people_pubs.sync.openalex_search import _build_filter, _iter_query_specs, _resolve_author_orcids


def test_build_filter_adds_the_author_orcid() -> None:
    filt = _build_filter(
        award=None,
        affiliation=None,
        from_year=2025,
        to_year=None,
        award_field="grants.award_number",
        author_orcid="0000-0002-1825-0097",
    )
    assert filt == "author.orcid:https://orcid.org/0000-0002-1825-0097,from_publication_date:2025-01-01"


def test_one_query_spec_per_orcid() -> None:
    specs = list(
        _iter_query_specs(
            [],
            [],
            "filter",
            "grants.award_number",
            from_year=None,
            to_year=None,
            author_orcids=["0000-0002-1825-0097", "0000-0001-5109-3700"],
        )
    )
    assert [ctx["author_orcid"] for _, _, ctx in specs] == ["0000-0002-1825-0097", "0000-0001-5109-3700"]
    assert all(search is None for _, search, _ in specs)


def test_without_orcids_the_specs_are_unchanged() -> None:
    specs = list(
        _iter_query_specs([], ["Example University"], "filter", "grants.award_number", from_year=None, to_year=None)
    )
    assert len(specs) == 1
    assert specs[0][0] == "authorships.institutions.display_name.search:Example University"


def test_resolve_normalises_and_deduplicates(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        openalex_search, "_load_all_people_orcids", lambda conn: ["0000-0002-1825-0097", "0000-0001-5109-3700"]
    )
    out = _resolve_author_orcids(
        object(),
        ["https://orcid.org/0000-0002-1825-0097", "not-an-orcid"],
        only_person_ids=None,
        all_people=True,
    )
    assert out == ["0000-0002-1825-0097", "0000-0001-5109-3700"]


def test_person_scopes_need_the_database() -> None:
    with pytest.raises(SystemExit):
        _resolve_author_orcids(None, [], only_person_ids=[1], all_people=False)
    with pytest.raises(SystemExit):
        _resolve_author_orcids(None, [], only_person_ids=None, all_people=True)


def test_main_accepts_the_author_scope_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = {}

    def fake_run(**kwargs):
        seen.update(kwargs)
        return openalex_search.SearchStats()

    monkeypatch.setattr(openalex_search, "run_openalex_search", fake_run)
    openalex_search.main(["--author-orcid", "0000-0002-1825-0097", "--no-db"])
    assert seen["author_orcids"] == ["0000-0002-1825-0097"]
    assert seen["all_people"] is False
