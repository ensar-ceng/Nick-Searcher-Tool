"""NickHunter - OSINT username enumeration with control-username verification."""

import argparse
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

DEFAULT_SITES_FILE = Path(__file__).with_name("sites.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

FOUND = "found"
NOT_FOUND = "not_found"
UNRELIABLE = "unreliable"  # site answers 200 even for users that do not exist
UNEXPECTED = "unexpected"
ERROR = "error"


def load_sites(path=DEFAULT_SITES_FILE):
    with open(path, "r", encoding="utf-8") as f:
        sites = json.load(f)
    for name, url in sites.items():
        if "{}" not in url:
            raise ValueError(f"URL for {name} has no '{{}}' placeholder: {url}")
    return sites


def classify(target_status, control_status):
    """Decide what a pair of HTTP status codes means."""
    if target_status == 200 and control_status == 404:
        return FOUND
    if target_status == 200 and control_status == 200:
        return UNRELIABLE
    if target_status == 404:
        return NOT_FOUND
    return UNEXPECTED


class NickHunter:
    def __init__(self, username, sites, show_only_positive=False, timeout=10, threads=10):
        self.username = username
        self.sites = sites
        self.show_only_positive = show_only_positive
        self.timeout = timeout
        self.threads = threads
        # A fresh random control name each run, so sites cannot special-case it.
        self.control_username = f"nx{uuid.uuid4().hex[:16]}"
        self.results = {}

    def check_site(self, site, url):
        try:
            control = requests.get(url.format(self.control_username), headers=HEADERS, timeout=self.timeout)
            target = requests.get(url.format(self.username), headers=HEADERS, timeout=self.timeout)
            status = classify(target.status_code, control.status_code)
            detail = target.status_code
        except requests.RequestException:
            status, detail = ERROR, None

        self.results[site] = status
        self._report(site, url.format(self.username), status, detail)
        return status

    def _report(self, site, target_url, status, detail):
        if status == FOUND:
            print(f"[+] FOUND on {site}: {target_url}")
        elif self.show_only_positive:
            return
        elif status == NOT_FOUND:
            print(f"[-] Not found: {site}")
        elif status == UNRELIABLE:
            print(f"[~] Unreliable (site returns 200 for any name): {site}")
        elif status == UNEXPECTED:
            print(f"[?] Unexpected status {detail}: {site}")
        else:
            print(f"[x] Connection error: {site}")

    def run(self, chosen_site=None):
        if chosen_site:
            matches = {k: v for k, v in self.sites.items() if k.lower() == chosen_site.lower()}
            if not matches:
                print(f"[!] Site not in registry: {chosen_site}")
                return []
            targets = matches
        else:
            targets = self.sites

        print(f"[*] Searching for '{self.username}' on {len(targets)} site(s)\n")
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            list(executor.map(lambda item: self.check_site(*item), targets.items()))
        return self.found_accounts()

    def found_accounts(self):
        return sorted(
            (site, self.sites[site].format(self.username))
            for site, status in self.results.items()
            if status == FOUND
        )


def save_results(found, output):
    with open(output, "w", encoding="utf-8") as f:
        for site, url in found:
            f.write(f"{site}: {url}\n")
    print(f"\n[*] {len(found)} account(s) saved to '{output}'.")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="NickHunter - OSINT Username Enumeration Tool")
    parser.add_argument("-u", "--username", required=True, help="Username to search for")
    parser.add_argument("-c", "--chosen_site", help="Only check this site (case-insensitive)")
    parser.add_argument("-p", "--positive", action="store_true", help="Show only positive results")
    parser.add_argument("-o", "--output", default="found_accounts.txt", help="Output file for found accounts")
    parser.add_argument("--sites", default=str(DEFAULT_SITES_FILE), help="JSON file of site URL templates")
    parser.add_argument("--timeout", type=float, default=10, help="Request timeout in seconds")
    parser.add_argument("--threads", type=int, default=10, help="Concurrent requests (default 10)")
    parser.add_argument("--list-sites", action="store_true", help="List supported sites and exit")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    sites = load_sites(args.sites)

    if args.list_sites:
        print("\n".join(sorted(sites)))
        return []

    hunter = NickHunter(args.username, sites, args.positive, args.timeout, args.threads)
    found = hunter.run(args.chosen_site)
    if found:
        save_results(found, args.output)
    else:
        print("\n[*] No accounts found.")
    return found


if __name__ == "__main__":
    main()
