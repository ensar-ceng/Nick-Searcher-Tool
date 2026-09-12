import requests
import argparse
from concurrent.futures import ThreadPoolExecutor

class NickHunter:
    def __init__(self, username, show_only_positive=False, chosen_site=None):
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"}
        self.username = username
        self.show_only_positive = show_only_positive
        self.chosen_site = chosen_site
        self.found_accounts = []
        self.sites = {
            "GitHub": "https://github.com/{}",
            "GitLab": "https://gitlab.com/{}",
            "Bitbucket": "https://bitbucket.org/{}",
            "Codeberg": "https://codeberg.org/{}",
            "SourceForge": "https://sourceforge.net/u/{}/",
            "Dev.to": "https://dev.to/{}",
            "Hashnode": "https://hashnode.com/@{}",
            "CodePen": "https://codepen.io/{}",
            "Replit": "https://replit.com/@{}",
            "Kaggle": "https://www.kaggle.com/{}",
            "Hugging Face": "https://huggingface.co/{}",
            "PyPI": "https://pypi.org/user/{}/",
            "npm": "https://www.npmjs.com/~{}",
            "Instagram": "https://www.instagram.com/{}",

            "Steam": "https://steamcommunity.com/id/{}",
            "Twitch": "https://www.twitch.tv/{}",
            "Chess.com": "https://www.chess.com/member/{}",
            "Lichess": "https://lichess.org/@/{}",
            "Roblox": "https://www.roblox.com/users/profile?username={}",
            "Speedrun.com": "https://www.speedrun.com/users/{}",
            "Modrinth": "https://modrinth.com/user/{}",
            "CurseForge": "https://www.curseforge.com/members/{}",
            "Itch.io": "https://{}.itch.io/",
            "FACEIT": "https://www.faceit.com/en/players/{}",

            "Reddit": "https://www.reddit.com/user/{}",
            "Bluesky": "https://bsky.app/profile/{}",
            "Threads": "https://www.threads.net/@{}",
            "Tumblr": "https://{}.tumblr.com/",
            "Quora": "https://www.quora.com/profile/{}",
            "Medium": "https://medium.com/@{}",
            "Substack": "https://{}.substack.com/",
            "Linktree": "https://linktr.ee/{}",
            "About.me": "https://about.me/{}",
            "Keybase": "https://keybase.io/{}",
            "Gravatar": "https://gravatar.com/{}",
            "Patreon": "https://www.patreon.com/{}",
            "Ko-fi": "https://ko-fi.com/{}",
            "Buy Me a Coffee": "https://www.buymeacoffee.com/{}",

            "YouTube": "https://www.youtube.com/@{}",
            "Dailymotion": "https://www.dailymotion.com/{}",
            "Vimeo": "https://vimeo.com/{}",
            "Kick": "https://kick.com/{}",
            "Rumble": "https://rumble.com/user/{}",

            "SoundCloud": "https://soundcloud.com/{}",
            "Bandcamp": "https://{}.bandcamp.com/",
            "Mixcloud": "https://www.mixcloud.com/{}/",
            "Last.fm": "https://www.last.fm/user/{}",
            "Audiomack": "https://audiomack.com/{}",
            "Genius": "https://genius.com/{}",
            "Discogs": "https://www.discogs.com/user/{}",

            "DeviantArt": "https://www.deviantart.com/{}",
            "Behance": "https://www.behance.net/{}",
            "Dribbble": "https://dribbble.com/{}",
            "ArtStation": "https://www.artstation.com/{}",
            "Pixiv": "https://www.pixiv.net/en/users/{}",
            "Flickr": "https://www.flickr.com/people/{}",
            "500px": "https://500px.com/p/{}",
            "Unsplash": "https://unsplash.com/@{}",
            "Pexels": "https://www.pexels.com/@{}",
            "Cara": "https://cara.app/{}",

            "Wattpad": "https://www.wattpad.com/user/{}",
            "Archive of Our Own": "https://archiveofourown.org/users/{}",
            "FanFiction": "https://www.fanfiction.net/u/{}",
            "Goodreads": "https://www.goodreads.com/user/show/{}",
            "BookWyrm": "https://bookwyrm.social/user/{}",

            "LinkedIn": "https://www.linkedin.com/in/{}",
            "ORCID": "https://orcid.org/{}",
            "ResearchGate": "https://www.researchgate.net/profile/{}",
            "Academia.edu": "https://independent.academia.edu/{}",

            "Strava": "https://www.strava.com/athletes/{}",
            "Garmin Connect": "https://connect.garmin.com/modern/profile/{}",
            "MyFitnessPal": "https://www.myfitnesspal.com/profile/{}"
        }

    def check_single_username(self, site , url):

        control_username = "x_y_z_qwerty_999_nonexistent_user"

        target_url = url.format(self.username)
        control_url = url.format(control_username)

        try:
            control_response = requests.get(control_url, headers=self.headers, timeout=10)
            target_response = requests.get(target_url, headers=self.headers, timeout=10)

            if target_response.status_code == 200 and control_response.status_code == 404:
                print(f"[+] FOUND on {site}: {target_url}")
                self.found_accounts.append((site, target_url))

            elif not self.show_only_positive:
                if target_response.status_code == 200 and control_response.status_code == 200:
                    print(f"[-] Not Found (False Positive Detected): {site}")
                elif target_response.status_code == 404:
                    print(f"[-] Not Found: {site}")
                else:
                    print(f"[?] Unexpected Status (Code: {target_response.status_code}): {site}")

        except requests.RequestException as e:
            if not self.show_only_positive:
                print(f"[x] Connection Error: {site}")

    def search_all(self):
        print(f"[*] Searching for username: {self.username}\n")
        print(f"[*] Total sites to check : {len(self.sites)}\n")

        if self.show_only_positive:
             print("[*] Displaying only positive results (Clean Mode)...\n")
        else:
             print("[*] Displaying all logs (Including errors)...\n")

        if self.chosen_site:
            if self.chosen_site in self.sites:
                print(f"[*] Searching only on: {self.chosen_site}\n")
                self.check_single_username(self.chosen_site, self.sites[self.chosen_site])
            else:
                print(f"[!] Specified site not found in registry: {self.chosen_site}")
        else:
               with ThreadPoolExecutor(max_workers=10) as executor:
                    for site,url in self.sites.items():
                        executor.submit(self.check_single_username, site ,url)

        if self.found_accounts != []:
            with open("found_accounts.txt", "w") as f:
                for site, url in self.found_accounts:
                    f.write(f"{site}: {url}\n")
            print("\n[*] Scan complete. Results saved to 'found_accounts.txt'.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Nick Hunter - OSINT Username Enumeration Tool")
    parser.add_argument("-u", "--username", help="Username to search for", required=True)
    parser.add_argument("-c", "--chosen_site", help="Specific site to search (optional)", required=False)
    parser.add_argument("-p", "--positive", help="Show only positive results (optional)", action="store_true")
    args = parser.parse_args()

    hunter = NickHunter(args.username, args.positive, args.chosen_site)
    hunter.search_all()