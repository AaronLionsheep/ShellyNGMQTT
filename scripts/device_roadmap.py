"""Keep the Device Roadmap issue in step with the devices in Shelly's API docs.

Run by .github/workflows/device-roadmap.yml, with GH_TOKEN and GH_REPO set for gh:

    python3 scripts/device_roadmap.py [--dry-run]

The roadmap is the one open issue labeled "device roadmap". It lists every device page
in Shelly's API docs, one per line, sorted into sections by status. Its body is the
only state: a line's checkbox and the issue and pull request numbers on it. One issue
can cover several devices by appearing on each of their lines.

- Supported: an issue on the line was closed as completed, or a pull request on it merged.
- Ignored: the box is checked, or every issue on the line was closed as not planned.
- In progress: an issue on the line is open.
- Untracked: nothing on the line. "new device" issues whose body links the device's docs
  page are added to the line; if there are none, one is opened for the device.

Each run adds devices new to the docs, opens issues for untracked devices (at most
MAX_NEW_ISSUES per run), and rewrites the roadmap body. It prints a Markdown report.
With --dry-run it opens no issues and prints the new body instead of saving it.
"""

import html
import json
import re
import subprocess
import sys
import urllib.request
from dataclasses import dataclass, field

DOCS_URL = "https://shelly-api-docs.shelly.cloud/"
SITEMAP_URL = DOCS_URL + "sitemap.xml"

# One page per device. Leaves out section indexes (ending in /) and pages for old firmware versions (gen2/0.14/...)
DEVICE_PAGE = re.compile(r"(?:gen2/Devices/Gen\d+|docs-ble/Devices/BLU(?:_ZB)?)/[^/]+")

ROADMAP_LABEL = "device roadmap"

# Limits the issues one run opens, so a change to the docs site can't flood the repository
MAX_NEW_ISSUES = 5

SUPPORTED = "Supported"
IN_PROGRESS = "In progress"
IGNORED = "Ignored"
UNTRACKED = "Untracked"

# Section headings and the help under each, in the order they appear in the roadmap
SECTIONS = {
    UNTRACKED: "Devices no issue covers yet. An issue is opened for each on the next run, unless its box is checked to ignore it.",
    IN_PROGRESS: "Devices with an open issue. Check a box to ignore the device.",
    SUPPORTED: "Devices with a completed issue or merged pull request.",
    IGNORED: "Devices the plugin won't support. Uncheck a box to track the device again; if it was ignored because its issue was closed as not planned, reopen the issue instead.",
}

HEADER = f"""This issue tracks every device in [Shelly's API docs]({DOCS_URL}) and is kept up to date by the Device roadmap workflow (`.github/workflows/device-roadmap.yml`). Keep it open.

Each device line can be edited:

- Check or uncheck its box to ignore a device or track it again.
- Add issue or pull request numbers (`#123`) after the link. One issue can go on several lines when it covers several devices.
- Add a note after ` — ` at the end of the line.

Everything else is rewritten when the workflow runs: after this issue is edited, after any issue is closed or reopened, and weekly."""

# A device line: optional checkbox, the docs link, issue references, then an optional note after a dash
LINE = re.compile(
    r"- (?:\[(?P<check>[ xX])\] )?\[(?P<name>[^\]]+)\]\("
    + re.escape(DOCS_URL)
    + r"(?P<path>[^)\s]+)\)(?P<refs>.*?)(?:\s+[—-]\s+(?P<note>.*))?"
)


@dataclass
class Device:
    """A device's line in the roadmap."""

    path: str
    """The device's docs page, relative to DOCS_URL (ex: gen2/Devices/Gen3/Shelly1G3)"""
    name: str
    refs: list[int] = field(default_factory=list)
    """Issue and pull request numbers for the device"""
    ignored: bool = False
    """Whether the box is checked"""
    note: str = ""

    @property
    def url(self) -> str:
        return DOCS_URL + self.path

    @classmethod
    def from_line(cls, line: str) -> "Device | None":
        """
        Read a device from a roadmap line.

        :param line: A line of the roadmap body.
        :return: The device, or None if the line isn't a device line.
        """
        match = LINE.fullmatch(line.strip())
        if match is None:
            return None
        refs = (int(ref) for ref in re.findall(r"#(\d+)", match["refs"]))
        return cls(
            path=match["path"],
            name=match["name"].strip(),
            refs=list(dict.fromkeys(refs)),
            ignored=match["check"] in ("x", "X"),
            note=(match["note"] or "").strip(),
        )

    def status(self, states: dict[int, str]) -> str:
        """
        Work out the device's status from its checkbox and linked issues.

        A completed issue or merged pull request wins over the checkbox, since the device
        is supported either way.

        :param states: Each issue's and pull request's state: "open", "completed", or
            "not_planned". A reference not in it counts as open, so a typo or a
            reference this run couldn't see never opens a duplicate issue.
        :return: One of SUPPORTED, IGNORED, IN_PROGRESS, or UNTRACKED.
        """
        found = [states.get(ref, "open") for ref in self.refs]
        if "completed" in found:
            return SUPPORTED
        if self.ignored:
            return IGNORED
        if "open" in found:
            return IN_PROGRESS
        if found:
            return IGNORED
        return UNTRACKED

    def line(self, status: str, in_docs: bool) -> str:
        """
        The device's roadmap line.

        :param status: The device's status, which sets the checkbox.
        :param in_docs: Whether the device's page is still in Shelly's docs.
        """
        check = {SUPPORTED: "", IGNORED: "[x] "}.get(status, "[ ] ")
        parts = [f"- {check}[{self.name}]({self.url})"]
        parts += [f"#{ref}" for ref in self.refs]
        if not in_docs:
            parts.append(":warning: no longer in Shelly's docs")
        if self.note:
            parts.append(f"— {self.note}")
        return " ".join(parts)


@dataclass
class Roadmap:
    """The devices in the roadmap issue, keyed by docs page."""

    devices: dict[str, Device] = field(default_factory=dict)

    @classmethod
    def parse(cls, body: str) -> "Roadmap":
        """
        Read the devices from the roadmap issue body. Lines that aren't device lines are
        skipped, and a page listed twice keeps its first line.
        """
        roadmap = cls()
        for line in body.replace("\r\n", "\n").split("\n"):
            device = Device.from_line(line)
            if device is not None:
                roadmap.devices.setdefault(device.path, device)
        return roadmap

    def render(self, states: dict[int, str], pages: set[str]) -> str:
        """
        The roadmap issue body: the header, then each non-empty section's devices sorted
        by docs page, which keeps each generation together.

        :param states: Issue and pull request states, see Device.status().
        :param pages: The device pages currently in Shelly's docs.
        """
        by_status = {status: [] for status in SECTIONS}
        for device in sorted(self.devices.values(), key=lambda device: device.path):
            by_status[device.status(states)].append(device)

        counts = ", ".join(
            f"{len(by_status[status])} {status.lower()}" for status in SECTIONS
        )
        lines = [HEADER, "", f"**{len(self.devices)} devices:** {counts}."]
        for status, devices in by_status.items():
            if devices:
                lines += ["", f"## {status}", "", SECTIONS[status], ""]
                lines += [
                    device.line(status, device.path in pages) for device in devices
                ]
        return "\n".join(lines) + "\n"


def device_pages(sitemap: str) -> set[str]:
    """The device pages in the docs sitemap, relative to DOCS_URL."""
    locs = re.findall(
        r"<loc>\s*" + re.escape(DOCS_URL) + r"([^<\s]+)\s*</loc>", sitemap
    )
    return {loc for loc in locs if DEVICE_PAGE.fullmatch(loc)}


def page_name(path: str, page: str) -> str:
    """
    A device name for the roadmap from its docs page.

    Gen3 and later pages often leave the generation out of their heading (the Gen3
    "Shelly 1 Mini" page), so it's added from the page's section.

    :param path: The page, relative to DOCS_URL.
    :param page: The page's HTML.
    :return: The page's first heading, or the last part of the path if it has none.
    """
    match = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.DOTALL)
    name = html.unescape(re.sub(r"<[^>]+>", " ", match[1])) if match else ""
    # Square brackets would end the Markdown link text early
    name = " ".join(name.replace("[", "(").replace("]", ")").split())
    name = name or path.rsplit("/", 1)[-1]
    generation = re.search(r"/Gen(\d+)/", path)
    if generation and int(generation[1]) >= 3 and "gen" not in name.lower():
        name += f" Gen{generation[1]}"
    return name


def linking_issues(path: str, issues: list[dict]) -> list[int]:
    """
    The "new device" issues whose body links a device's docs page, oldest first.

    Other issues are left out: an enhancement that links a device's page as an example
    would otherwise mark the device supported when it's closed.

    :param path: The device's page, relative to DOCS_URL.
    :param issues: Issues with "number", "body", and "labels".
    """
    link = re.compile(re.escape(DOCS_URL + path) + r"(?![\w-])")
    return sorted(
        issue["number"]
        for issue in issues
        if any(label["name"] == "new device" for label in issue["labels"])
        and link.search(issue["body"] or "")
    )


def issue_states(issues: list[dict], merged_prs: list[dict]) -> dict[int, str]:
    """
    The state of each issue and merged pull request, see Device.status().

    :param issues: Issues from gh issue list, with "number", "state", and "stateReason".
    :param merged_prs: Merged pull requests from gh pr list, with "number".
    """
    states = {pr["number"]: "completed" for pr in merged_prs}
    for issue in issues:
        if issue["state"] == "OPEN":
            states[issue["number"]] = "open"
        elif issue["stateReason"] == "COMPLETED":
            states[issue["number"]] = "completed"
        else:
            # Not planned or duplicate. A duplicate's device line should name the issue it duplicates
            states[issue["number"]] = "not_planned"
    return states


def new_issue_body(device: Device, roadmap: int) -> str:
    """The body of the issue opened for an untracked device."""
    return f"""The [{device.name}]({device.url}) is in Shelly's API docs, but the plugin doesn't support it yet. Opened by the device roadmap (#{roadmap}).

Anyone who owns one can help by commenting with the device data asked for in the new device request form.

If the plugin won't support this device, close this issue as not planned. The roadmap then lists it as ignored, and no new issue is opened for it.
"""


def gh(*args: str) -> str:
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True
    ).stdout


def fetch(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"User-Agent": "ShellyNGMQTT device roadmap"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def roadmap_issue() -> dict:
    found = json.loads(
        gh(
            "issue",
            "list",
            "--label",
            ROADMAP_LABEL,
            "--state",
            "open",
            "--json",
            "number,body",
        )
    )
    if len(found) != 1:
        raise SystemExit(
            f"Expected one open issue labeled '{ROADMAP_LABEL}', found {len(found)}"
        )
    return found[0]


def main(argv: list[str]) -> int:
    dry_run = "--dry-run" in argv[1:]
    issue = roadmap_issue()
    roadmap = Roadmap.parse(issue["body"])

    pages = device_pages(fetch(SITEMAP_URL))
    if not pages:
        raise SystemExit(
            f"No device pages in {SITEMAP_URL}; has the docs site changed?"
        )
    added = sorted(pages - roadmap.devices.keys())
    for path in added:
        roadmap.devices[path] = Device(path, page_name(path, fetch(DOCS_URL + path)))

    issues = json.loads(
        gh(
            "issue",
            "list",
            "--state",
            "all",
            "--limit",
            "5000",
            "--json",
            "number,state,stateReason,body,labels",
        )
    )
    merged = json.loads(
        gh("pr", "list", "--state", "merged", "--limit", "5000", "--json", "number")
    )
    states = issue_states(issues, merged)

    # Link issues filed before the device was tracked, and ones a run opened but couldn't save
    report = []
    for device in sorted(roadmap.devices.values(), key=lambda device: device.path):
        if device.status(states) != UNTRACKED:
            continue
        device.refs = linking_issues(device.path, issues)
        if device.refs:
            refs = ", ".join(f"#{ref}" for ref in device.refs)
            report.append(f"- Linked {refs} to {device.name}")
            continue
        opened = sum(line.startswith("- Opened") for line in report)
        if dry_run or opened == MAX_NEW_ISSUES:
            continue
        protocol = "blu" if device.path.startswith("docs-ble/") else "mqtt"
        url = gh(
            "issue",
            "create",
            "--title",
            f"Add support for {device.name}",
            "--label",
            "new device",
            "--label",
            f"protocol:{protocol}",
            "--body",
            new_issue_body(device, issue["number"]),
        )
        number = int(url.strip().rsplit("/", 1)[-1])
        device.refs = [number]
        states[number] = "open"
        report.append(f"- Opened #{number} for {device.name}")

    body = roadmap.render(states, pages)
    statuses = [device.status(states) for device in roadmap.devices.values()]
    missing = sorted(roadmap.devices.keys() - pages)

    print(f"## Device roadmap (#{issue['number']})\n")
    print(
        f"{len(pages)} device pages in Shelly's docs, {len(added)} new to the roadmap.\n"
    )
    print("\n".join(report) or "No issues opened or linked.")
    if UNTRACKED in statuses:
        reason = (
            "dry run" if dry_run else f"at most {MAX_NEW_ISSUES} are opened per run"
        )
        print(
            f"\n{statuses.count(UNTRACKED)} device(s) still need an issue ({reason})."
        )
    if missing:
        print("\nNo longer in Shelly's docs:\n")
        print("\n".join(f"- `{path}`" for path in missing))

    if dry_run:
        print("\n### New roadmap body\n\n````markdown\n" + body + "````")
        return 0
    if body == issue["body"].replace("\r\n", "\n"):
        print("\nThe roadmap is already up to date.")
        return 0
    # Saving over an edit made during this run would lose it; the edit starts another run instead
    if roadmap_issue()["body"] != issue["body"]:
        print("\nThe roadmap was edited during this run, so the next run updates it.")
        return 0
    gh("issue", "edit", str(issue["number"]), "--body", body)
    print("\nUpdated the roadmap.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
