"""Non-blocking GitHub release version checker using only the Python standard library."""

import json
import re
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable, Tuple

GITHUB_REPO = "MelTheZealot/HitMe-Quiz"


@dataclass
class UpdateCheckResult:
    """Outcome of checking GitHub for a newer release."""

    status: str  # "up_to_date", "update_available", or "error"
    current_version: str
    latest_version: str = ""
    download_url: str = ""
    message: str = ""


def parse_version(tag: str) -> Tuple[int, ...]:
    """Parse a semantic version string like 'v1.10.0' into a comparable int tuple."""
    cleaned = tag.strip().lstrip("vV")
    nums = [int(part) for part in re.findall(r"\d+", cleaned)]
    return tuple(nums) if nums else (0,)


def _fetch_json(url: str, timeout: float) -> object:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "HitMe-Quiz-Updater",
            "Accept": "application/vnd.github+json",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_for_updates(
    current_version: str,
    repo: str = GITHUB_REPO,
    timeout: float = 5.0,
) -> UpdateCheckResult:
    """Synchronously query GitHub Releases (with /tags fallback) for updates."""
    latest_tag = ""
    download_url = f"https://github.com/{repo}/releases"

    try:
        try:
            release = _fetch_json(
                f"https://api.github.com/repos/{repo}/releases/latest",
                timeout=timeout,
            )
            if isinstance(release, dict):
                latest_tag = str(release.get("tag_name", "")).strip()
                download_url = str(release.get("html_url", download_url))
        except urllib.error.HTTPError as err:
            if err.code == 404:
                tags = _fetch_json(
                    f"https://api.github.com/repos/{repo}/tags",
                    timeout=timeout,
                )
                if isinstance(tags, list) and tags:
                    latest_tag = str(tags[0].get("name", "")).strip()
                    download_url = (
                        f"https://github.com/{repo}/releases/tag/{latest_tag}"
                    )
                else:
                    return UpdateCheckResult(
                        status="up_to_date",
                        current_version=current_version,
                        latest_version=current_version,
                        download_url=download_url,
                        message=f"You are on the latest version ({current_version}).",
                    )
            elif err.code in (403, 429):
                return UpdateCheckResult(
                    status="error",
                    current_version=current_version,
                    message="GitHub API rate limit reached. Please try again in a few minutes.",
                )
            else:
                raise

        if not latest_tag:
            return UpdateCheckResult(
                status="error",
                current_version=current_version,
                message="Could not determine the latest version from GitHub.",
            )

        if parse_version(latest_tag) > parse_version(current_version):
            return UpdateCheckResult(
                status="update_available",
                current_version=current_version,
                latest_version=latest_tag,
                download_url=download_url,
                message=(
                    f"A new version ({latest_tag}) is available! "
                    f"You are currently on {current_version}."
                ),
            )

        return UpdateCheckResult(
            status="up_to_date",
            current_version=current_version,
            latest_version=latest_tag,
            download_url=download_url,
            message=f"You are on the latest version ({current_version}).",
        )
    except (
        urllib.error.URLError,
        urllib.error.HTTPError,
        TimeoutError,
        OSError,
        json.JSONDecodeError,
        ValueError,
    ):
        return UpdateCheckResult(
            status="error",
            current_version=current_version,
            message="Could not reach GitHub right now. Check your internet connection and try again.",
        )


def check_for_updates_async(
    current_version: str,
    on_complete: Callable[[UpdateCheckResult], None],
    schedule_fn: Callable[[int, Callable[[], None]], object],
    repo: str = GITHUB_REPO,
    timeout: float = 5.0,
) -> threading.Thread:
    """Run check_for_updates in a background thread and invoke on_complete on UI thread."""

    def _worker() -> None:
        result = check_for_updates(
            current_version=current_version, repo=repo, timeout=timeout
        )
        schedule_fn(0, lambda: on_complete(result))

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
    return thread
