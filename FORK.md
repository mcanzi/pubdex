# This fork

This is a fork of [PubDex](https://github.com/CCU-UKN/pubdex), used to count the publications of
the members of LingLab, the linguistics labs at the University of Konstanz. It runs once a week in
the build of a private website. The changes are on the branch `linglab`; `main` follows upstream.

Everything changed here is listed below. Each changed file also says so where the change is.

## OpenAlex search by ORCID iD

`DB/people_pubs/sync/openalex_search.py` can search by author as well as by grant and affiliation:

| Option | What it searches |
|---|---|
| `--author-orcid <iD>` | the works OpenAlex links to this ORCID iD (repeatable) |
| `--only-person-id <ids>` | the same, for the ORCID iDs of these people in the database |
| `--all-people` | the same, for every ORCID iD in the database |

```bash
python -m people_pubs.sync.openalex_search --all-people --from-year 2024
```

Why: many members' ORCID profiles list few or no works, so `orcid_works` finds little. OpenAlex
links works to an ORCID iD even when the profile is empty. For three LingLab professors, ORCID
listed 0 to 2 works and OpenAlex 93 to 182.

How: each iD is one OpenAlex query with the filter `author.orcid:https://orcid.org/<iD>`, which
goes through the same ingestion as the existing searches. The filter stays in the stored payload,
so an attribution rule with the iD as its pattern attributes those works. The search refuses to run
with no award, affiliation or iD, which would otherwise ask for all of OpenAlex. Works without a DOI
are skipped, as in the other OpenAlex searches.

Files: `DB/people_pubs/sync/openalex_search.py`, its tests in
`DB/tests/test_openalex_author_orcid.py`, and the examples in `DB/SCRIPTS.md`.

## Not changed

The schema, the other commands, the deployment files and the release record are as upstream. The
version in `VERSION` is upstream's: this fork makes no releases.
