# NickHunter

**NickHunter** is a high-performance, multi-threaded OSINT (Open-Source Intelligence) tool designed for rapid username enumeration across 70+ global platforms, developer networks, and gaming forums. 

Unlike basic scrapers that fall victim to "False Positive 200 OK" responses (commonly used by modern platforms like Reddit, Steam, and Twitch to deter bots), NickHunter implements a dynamic **Control String Verification** system to guarantee the authenticity of the discovered profiles.

## Features

* **Multi-Threaded Architecture:** Utilizes `ThreadPoolExecutor` to scan 70+ platforms simultaneously, reducing scan times from minutes to mere seconds.
* **Smart False-Positive Detection:** Verifies each result against a random, non-existent control username generated for every run, and marks sites that answer 200 for everyone as unreliable instead of reporting them.
* **Surgical Precision Mode:** Allows targeting a specific platform instead of launching a full-scale scan using the `-c` argument.
* **Clean Output Engine:** Suppresses connection errors, regional ISP blocks, and 404s to deliver a noise-free, positive-only terminal experience using the `-p` argument.
* **Editable Site Registry:** All platforms live in `sites.json`; add or fix a site without touching the code.
* **Automated Data Persistence:** Automatically generates a formatted `found_accounts.txt` report upon scan completion for evidence logging.

## Prerequisites

NickHunter requires **Python 3.10+** and the `requests` library.

`pip install -r requirements.txt`

## Usage

**Basic Global Scan:**
`python hunter.py -u <username>`

**Clean Mode (Positive Results Only):**
`python hunter.py -u <username> -p`

**Targeted Platform Scan (case-insensitive):**
`python hunter.py -u <username> -c github`

**List supported sites:**
`python hunter.py -u x --list-sites`

**Other options:**

| Option | Default | Description |
|---|---|---|
| `-o, --output` | `found_accounts.txt` | Where found accounts are saved |
| `--sites` | `sites.json` | Custom site registry |
| `--timeout` | 10 | Request timeout (seconds) |
| `--threads` | 10 | Concurrent requests |

## Adding a Site

Add an entry to `sites.json`, using `{}` where the username goes:

```json
"Example": "https://example.com/users/{}"
```

## Tests

```bash
pip install pytest
python -m pytest
```

## How the "False-Positive 200" Detection Works

Many modern web platforms return a `200 OK` HTTP status code even if a user profile does not exist (often redirecting to a login page). NickHunter solves this by:

1. Sending a request to the target username.
2. Sending a request to a random control username that cannot exist (a new one is generated every run).
3. If both return `200 OK`, the site is marked **unreliable** for this method. A true positive is only registered if the target returns `200 OK` while the control returns `404 Not Found`.

## Disclaimer

This tool is developed strictly for **educational purposes and passive reconnaissance**. It does not perform brute-force attacks, credential stuffing, or any intrusive network actions. The developer is not responsible for any misuse of this tool.

---
*Developed by ensar-ceng*