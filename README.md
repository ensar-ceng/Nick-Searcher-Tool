# NickHunter

**NickHunter** is a high-performance, multi-threaded OSINT (Open-Source Intelligence) tool designed for rapid username enumeration across 70+ global platforms, developer networks, and gaming forums. 

Unlike basic scrapers that fall victim to "False Positive 200 OK" responses (commonly used by modern platforms like Reddit, Steam, and Twitch to deter bots), NickHunter implements a dynamic **Control String Verification** system to guarantee the authenticity of the discovered profiles.

## Features

* **Multi-Threaded Architecture:** Utilizes `ThreadPoolExecutor` to scan 70+ platforms simultaneously, reducing scan times from minutes to mere seconds.
* **Smart False-Positive Detection:** Bypasses platform-level bot deceptions by dynamically verifying target status against a non-existent control string.
* **Surgical Precision Mode:** Allows targeting a specific platform instead of launching a full-scale scan using the `-c` argument.
* **Clean Output Engine:** Suppresses connection errors, regional ISP blocks, and 404s to deliver a noise-free, positive-only terminal experience using the `-p` argument.
* **Automated Data Persistence:** Automatically generates a formatted `found_accounts.txt` report upon scan completion for evidence logging.

## Prerequisites

NickHunter requires **Python 3.7+** and the `requests` library.

`pip install requests`

## Usage

NickHunter is strictly CLI-based and utilizes standard argument parsing.

**Basic Global Scan:**
Scans all 70+ platforms for the specified username.
`python hunter.py -u <username>`

**Clean Mode (Positive Results Only):**
Hides all 404s, connection resets, and False-Positive detections.
`python hunter.py -u <username> -p`

**Targeted Platform Scan:**
Scans only a specific platform from the target registry.
`python hunter.py -u <username> -c GitHub`

**Combined Flags:**
`python hunter.py -u <username> -c Steam -p`

## How the "False-Positive 200" Detection Works

Many modern web platforms return a `200 OK` HTTP status code even if a user profile does not exist (often redirecting to a login page). NickHunter solves this by:

1. Sending a request to the target username.
2. Sending a simultaneous request to an intentionally absurd control username.
3. If both return `200 OK`, the tool flags the site as deceptive. A true positive is only registered if the target returns `200 OK` while the control returns `404 Not Found`.

## Disclaimer

This tool is developed strictly for **educational purposes and passive reconnaissance**. It does not perform brute-force attacks, credential stuffing, or any intrusive network actions. The developer is not responsible for any misuse of this tool.

---
*Developed by ensar-ceng*