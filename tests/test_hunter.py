import json

import pytest
import requests

import hunter


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


def fake_get_factory(table):
    """table maps (site_host, is_control) -> status code or exception."""
    def fake_get(url, headers=None, timeout=None):
        for (host, is_control), result in table.items():
            if host in url and (("nx" in url.rsplit("/", 1)[-1]) == is_control):
                if isinstance(result, Exception):
                    raise result
                return FakeResponse(result)
        return FakeResponse(404)
    return fake_get


@pytest.mark.parametrize("target,control,expected", [
    (200, 404, hunter.FOUND),
    (200, 200, hunter.UNRELIABLE),
    (404, 404, hunter.NOT_FOUND),
    (403, 404, hunter.UNEXPECTED),
])
def test_classify(target, control, expected):
    assert hunter.classify(target, control) == expected


def test_bundled_sites_file_is_valid():
    sites = hunter.load_sites()
    assert len(sites) >= 70
    assert all("{}" in url for url in sites.values())


def test_load_sites_rejects_missing_placeholder(tmp_path):
    bad = tmp_path / "sites.json"
    bad.write_text(json.dumps({"Bad": "https://example.com/user"}))
    with pytest.raises(ValueError):
        hunter.load_sites(bad)


def test_run_classifies_each_site(monkeypatch):
    sites = {
        "Alpha": "https://alpha.test/{}",
        "Beta": "https://beta.test/{}",
        "Gamma": "https://gamma.test/{}",
    }
    monkeypatch.setattr(hunter.requests, "get", fake_get_factory({
        ("alpha.test", False): 200, ("alpha.test", True): 404,
        ("beta.test", False): 200, ("beta.test", True): 200,
        ("gamma.test", False): requests.ConnectionError(), ("gamma.test", True): 404,
    }))
    h = hunter.NickHunter("someone", sites)
    found = h.run()
    assert found == [("Alpha", "https://alpha.test/someone")]
    assert h.results == {"Alpha": hunter.FOUND, "Beta": hunter.UNRELIABLE, "Gamma": hunter.ERROR}


def test_chosen_site_is_case_insensitive(monkeypatch):
    calls = []
    monkeypatch.setattr(hunter.requests, "get", lambda url, **kw: calls.append(url) or FakeResponse(404))
    h = hunter.NickHunter("someone", {"GitHub": "https://github.com/{}", "GitLab": "https://gitlab.com/{}"})
    h.run("github")
    assert all("github.com" in url for url in calls) and len(calls) == 2
