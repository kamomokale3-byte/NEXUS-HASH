"""Read-only public OSINT helpers.

Results are leads, not identity verification. Profile pages may require login,
use anti-bot protection, redirect, or reserve usernames.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote
from urllib.request import Request, urlopen


PLATFORM_TEMPLATES = (
    ("GitHub", "https://github.com/{username}"),
    ("GitLab", "https://gitlab.com/{username}"),
    ("Reddit", "https://www.reddit.com/user/{username}"),
    ("X / Twitter", "https://x.com/{username}"),
    ("Instagram", "https://www.instagram.com/{username}/"),
    ("TikTok", "https://www.tiktok.com/@{username}"),
    ("YouTube", "https://www.youtube.com/@{username}"),
    ("Twitch", "https://www.twitch.tv/{username}"),
    ("Pinterest", "https://www.pinterest.com/{username}/"),
    ("Medium", "https://medium.com/@{username}"),
    ("Tumblr", "https://{username}.tumblr.com/"),
    ("Flickr", "https://www.flickr.com/people/{username}/"),
    ("Steam", "https://steamcommunity.com/id/{username}"),
    ("Scratch", "https://scratch.mit.edu/users/{username}/"),
    ("Dev.to", "https://dev.to/{username}"),
    ("Keybase", "https://keybase.io/{username}"),
)


def normalize_username(value):
    """Normalize a username without accepting URL paths or control characters."""
    value = value.strip().lstrip("@").split("?")[0].split("/")[0]
    return "".join(character for character in value if character.isprintable()).strip()


def build_name_searches(name):
    encoded = quote(name.strip())
    return (
        ("DuckDuckGo", f"https://duckduckgo.com/?q=%22{encoded}%22"),
        ("Google", f"https://www.google.com/search?q=%22{encoded}%22"),
        ("Bing", f"https://www.bing.com/search?q=%22{encoded}%22"),
        ("Brave", f"https://search.brave.com/search?q=%22{encoded}%22"),
        ("LinkedIn", f"https://www.linkedin.com/search/results/all/?keywords={encoded}"),
    )


def check_public_profile(platform, url, timeout=8):
    """Best-effort HTTP check for a public profile URL."""
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (authorized OSINT tester)"})
    try:
        with urlopen(request, timeout=timeout) as response:
            status = response.status
            final_url = response.geturl()

            if status == 200:
                if final_url and final_url.rstrip("/") != url.rstrip("/"):
                    return platform, "Possible match", final_url
                return platform, "Public page", final_url

            return platform, f"HTTP {status}", final_url
    except Exception as error:
        message = str(error)
        if "404" in message:
            return platform, "Not found / unavailable", url
        if "403" in message or "429" in message:
            return platform, "Blocked or rate-limited", url
        return platform, "Could not verify", url


def check_username(username, timeout=8, max_workers=6):
    username = normalize_username(username)
    if not username:
        raise ValueError("A username is required")

    results = []
    profiles = [(name, template.format(username=quote(username, safe=""))) for name, template in PLATFORM_TEMPLATES]

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(check_public_profile, name, url, timeout): name
            for name, url in profiles
        }
        for future in as_completed(futures):
            results.append(future.result())

    return username, sorted(results, key=lambda item: item[0].lower())
