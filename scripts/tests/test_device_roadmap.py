import pytest

from scripts.device_roadmap import (
    DOCS_URL,
    IGNORED,
    IN_PROGRESS,
    MAX_NEW_ISSUES,
    SUPPORTED,
    UNTRACKED,
    Device,
    Roadmap,
    device_pages,
    issue_states,
    linking_issues,
    new_issue_body,
    page_name,
)

PATH = "gen2/Devices/Gen3/Shelly1G3"
URL = DOCS_URL + PATH


def test_from_line_unchecked_with_refs_and_note():
    """A full line reads its name, page, references, and note"""
    device = Device.from_line(
        f"- [ ] [Shelly 1 Gen3]({URL}) #213 #223 — Waiting on data"
    )
    assert device == Device(PATH, "Shelly 1 Gen3", [213, 223], False, "Waiting on data")


@pytest.mark.parametrize("check", ["x", "X"])
def test_from_line_checked(check):
    """GitHub writes a checked box as [x], and people may type [X]"""
    assert Device.from_line(f"- [{check}] [Shelly 1 Gen3]({URL})").ignored


def test_from_line_without_checkbox():
    """Supported lines have no checkbox and aren't ignored"""
    device = Device.from_line(f"- [Shelly 1 Gen3]({URL}) #2")
    assert device.refs == [2]
    assert not device.ignored


def test_from_line_hyphen_note():
    """A note can follow a plain hyphen, since an em dash is hard to type"""
    device = Device.from_line(f"- [x] [Shelly 1 Gen3]({URL}) - Not planned, see #222")
    assert device.note == "Not planned, see #222"
    assert device.refs == []


def test_from_line_note_refs_not_linked():
    """Issue numbers in the note are kept as text, not linked to the device"""
    device = Device.from_line(f"- [ ] [Shelly 1 Gen3]({URL}) #5 — like #6")
    assert device.refs == [5]
    assert device.note == "like #6"


def test_from_line_duplicate_refs():
    """A reference written twice is kept once, in order"""
    assert Device.from_line(f"- [ ] [Shelly 1 Gen3]({URL}) #9 #3 #9").refs == [9, 3]


def test_from_line_drops_other_text():
    """Text between the link and the note is dropped, like the generated missing-page warning"""
    line = f"- [ ] [Shelly 1 Gen3]({URL}) #4 :warning: no longer in Shelly's docs"
    device = Device.from_line(line)
    assert device.refs == [4]
    assert device.note == ""


def test_from_line_hyphenated_name():
    """Hyphens inside the name, like 0-10V, aren't read as a note"""
    path = "gen2/Devices/Gen2/ShellyPlus10V"
    device = Device.from_line(f"- [Shelly Plus 0-10V Dimmer]({DOCS_URL}{path}) #182")
    assert device.name == "Shelly Plus 0-10V Dimmer"
    assert device.note == ""


def test_from_line_surrounding_whitespace():
    """Indentation and trailing spaces from editing in the browser are ignored"""
    assert Device.from_line(f"  - [ ] [Shelly 1 Gen3]({URL})  ").path == PATH


@pytest.mark.parametrize(
    "line",
    [
        "",
        "## In progress",
        "Devices with an open issue.",
        "- A plain list item",
        "- [ ] [Shelly 1 Gen3](https://example.com/gen2/Devices/Gen3/Shelly1G3)",
        f"- [?] [Shelly 1 Gen3]({URL})",
        f"- [ ] Shelly 1 Gen3 {URL}",
        f"* [ ] [Shelly 1 Gen3]({URL})",
    ],
)
def test_from_line_not_a_device(line):
    """Headings, help text, other links, and malformed lines aren't devices"""
    assert Device.from_line(line) is None


@pytest.mark.parametrize(
    ("refs", "ignored", "states", "expected"),
    [
        ([], False, {}, UNTRACKED),
        ([], True, {}, IGNORED),
        ([1], False, {1: "open"}, IN_PROGRESS),
        ([1], True, {1: "open"}, IGNORED),
        ([1], False, {1: "completed"}, SUPPORTED),
        ([1], True, {1: "completed"}, SUPPORTED),
        ([1], False, {1: "not_planned"}, IGNORED),
        ([1, 2], False, {1: "not_planned", 2: "open"}, IN_PROGRESS),
        ([1, 2], False, {1: "open", 2: "completed"}, SUPPORTED),
        ([1, 2], False, {1: "not_planned", 2: "not_planned"}, IGNORED),
        ([99], False, {}, IN_PROGRESS),
    ],
)
def test_status(refs, ignored, states, expected):
    """Completed wins, then the checkbox, then open issues; unknown references count as open so no duplicate is opened"""
    assert Device(PATH, "Shelly 1 Gen3", refs, ignored).status(states) == expected


TRACKED = Device(PATH, "Shelly 1 Gen3", [213, 223], False, "Waiting on data")


@pytest.mark.parametrize(
    "device, status",
    [
        (TRACKED, UNTRACKED),
        (TRACKED, IN_PROGRESS),
        (TRACKED, SUPPORTED),
        (Device(PATH, "Shelly 1 Gen3", [], True, "Not planned"), IGNORED),
    ],
    ids=["untracked", "in-progress", "supported", "ignored"],
)
def test_line_round_trip(device, status):
    """Each status's line reads back as the same device"""
    assert Device.from_line(device.line(status, True)) == device


def test_line_checkbox_per_status():
    """Supported lines have no box, ignored lines a checked one, and the rest an empty one"""
    device = Device(PATH, "Shelly 1 Gen3")
    assert device.line(SUPPORTED, True) == f"- [Shelly 1 Gen3]({URL})"
    assert device.line(IGNORED, True) == f"- [x] [Shelly 1 Gen3]({URL})"
    assert device.line(IN_PROGRESS, True) == f"- [ ] [Shelly 1 Gen3]({URL})"


def test_line_missing_from_docs():
    """A page gone from Shelly's docs is flagged, ahead of the note"""
    line = Device(PATH, "Shelly 1 Gen3", [7], note="Old").line(IN_PROGRESS, False)
    assert line.endswith("#7 :warning: no longer in Shelly's docs — Old")


def roadmap_body():
    """A roadmap with one device in each section, plus text that isn't device lines"""
    return "\n".join(
        [
            "Some header text",
            "## Whatever",
            f"- [ ] [Untracked One]({DOCS_URL}gen2/Devices/Gen4/A)",
            f"- [ ] [In Progress One]({DOCS_URL}gen2/Devices/Gen3/B) #10",
            f"- [Supported One]({DOCS_URL}docs-ble/Devices/BLU/c) #11",
            f"- [x] [Ignored One]({DOCS_URL}gen2/Devices/Gen2/D) — Not planned",
        ]
    )


STATES = {10: "open", 11: "completed"}


def test_parse_reads_device_lines():
    """Only device lines are read, keyed by page"""
    roadmap = Roadmap.parse(roadmap_body())
    assert sorted(roadmap.devices) == [
        "docs-ble/Devices/BLU/c",
        "gen2/Devices/Gen2/D",
        "gen2/Devices/Gen3/B",
        "gen2/Devices/Gen4/A",
    ]


def test_parse_windows_line_endings():
    """GitHub stores browser-edited bodies with CRLF line endings"""
    roadmap = Roadmap.parse(roadmap_body().replace("\n", "\r\n"))
    assert roadmap.devices["gen2/Devices/Gen2/D"].note == "Not planned"


def test_parse_duplicate_page_keeps_first():
    """A page pasted twice keeps its first line, so one edit isn't silently overridden"""
    body = f"- [ ] [First]({URL}) #1\n- [x] [Second]({URL}) #2"
    assert Roadmap.parse(body).devices[PATH].name == "First"


def test_parse_empty():
    """A new, empty roadmap issue has no devices"""
    assert Roadmap.parse("").devices == {}


def test_render_sections():
    """Devices are sorted into sections in order, with counts and help text"""
    pages = {
        "gen2/Devices/Gen4/A",
        "gen2/Devices/Gen3/B",
        "docs-ble/Devices/BLU/c",
        "gen2/Devices/Gen2/D",
    }
    body = Roadmap.parse(roadmap_body()).render(STATES, pages)
    headings = [line for line in body.splitlines() if line.startswith("## ")]
    assert headings == ["## Untracked", "## In progress", "## Supported", "## Ignored"]
    assert "**4 devices:** 1 untracked, 1 in progress, 1 supported, 1 ignored." in body
    assert "Some header text" not in body


def test_render_skips_empty_sections():
    """Sections without devices are left out"""
    body = Roadmap.parse(f"- [ ] [Shelly 1 Gen3]({URL}) #10").render(STATES, {PATH})
    assert "## In progress" in body
    assert "## Untracked" not in body


def test_render_round_trip():
    """Rendering what was parsed from a rendered roadmap changes nothing"""
    pages = {"gen2/Devices/Gen4/A", "gen2/Devices/Gen3/B"}
    once = Roadmap.parse(roadmap_body()).render(STATES, pages)
    assert Roadmap.parse(once).render(STATES, pages) == once


def test_render_sorted_by_page():
    """Devices are sorted by page, keeping each generation together"""
    body = "\n".join(
        f"- [ ] [{name}]({DOCS_URL}{path}) #10"
        for name, path in [
            ("Z", "gen2/Devices/Gen2/Z"),
            ("A", "gen2/Devices/Gen4/A"),
            ("M", "gen2/Devices/Gen3/M"),
        ]
    )
    rendered = Roadmap.parse(body).render(STATES, set())
    assert rendered.index("[Z]") < rendered.index("[M]") < rendered.index("[A]")


def test_device_pages_filters_sitemap():
    """Only device pages are kept: no section indexes, old firmware versions, or other docs"""
    sitemap = "".join(
        f"<url><loc>{DOCS_URL}{path}</loc></url>"
        for path in [
            "gen2/Devices/Gen2/ShellyPlus1",
            "gen2/Devices/Gen3/Shelly1G3",
            "gen2/Devices/Gen4/ShellyI4G4",
            "docs-ble/Devices/BLU/motion",
            "docs-ble/Devices/BLU_ZB/ht_ZB",
            "gen2/Devices/Gen3/",
            "docs-ble/Devices/",
            "gen2/0.14/Devices/ShellyPlus1",
            "gen2/Devices/ShellyX/XMOD1",
            "gen2/Devices/PoweredByShelly/ShellyCury",
            "gen2/ComponentsAndServices/Switch",
            "gen2/Devices/Gen3/Shelly1G3/extra",
        ]
    )
    assert device_pages(sitemap) == {
        "gen2/Devices/Gen2/ShellyPlus1",
        "gen2/Devices/Gen3/Shelly1G3",
        "gen2/Devices/Gen4/ShellyI4G4",
        "docs-ble/Devices/BLU/motion",
        "docs-ble/Devices/BLU_ZB/ht_ZB",
    }


def test_device_pages_other_site():
    """Pages on other sites aren't devices, even with a matching path"""
    assert (
        device_pages("<loc>https://example.com/gen2/Devices/Gen3/Shelly1G3</loc>")
        == set()
    )


def test_device_pages_empty():
    """An empty or unexpected sitemap gives no pages, which the caller treats as an error"""
    assert device_pages("") == set()
    assert device_pages("<html>Not found</html>") == set()


@pytest.mark.parametrize(
    ("path", "page", "expected"),
    [
        (
            "gen2/Devices/Gen3/ShellyMini1G3",
            "<h1>Shelly 1 Mini</h1>",
            "Shelly 1 Mini Gen3",
        ),
        ("gen2/Devices/Gen4/ShellyI4G4", "<h1>Shelly I4 Gen4</h1>", "Shelly I4 Gen4"),
        (
            "gen2/Devices/Gen2/ShellyPlus1",
            "<h1>Shelly Plus 1 (Mini)</h1>",
            "Shelly Plus 1 (Mini)",
        ),
        (
            "docs-ble/Devices/BLU/ht",
            "<h1 class='t'>Shelly BLU H&amp;T</h1>",
            "Shelly BLU H&T",
        ),
        ("docs-ble/Devices/BLU/x", "<h1>Shelly <b>BLU</b>\n  X</h1>", "Shelly BLU X"),
        ("docs-ble/Devices/BLU/x", "<h1>Shelly [Beta]</h1>", "Shelly (Beta)"),
        ("gen2/Devices/Gen3/ShellyFoo", "<p>No heading</p>", "ShellyFoo Gen3"),
        ("docs-ble/Devices/BLU/x", "<h1>  </h1>", "x"),
        ("gen2/Devices/Gen12/ShellyFoo", "<h1>Shelly Foo</h1>", "Shelly Foo Gen12"),
        ("gen2/Devices/Gen3/Plug", "<h1>Shelly Plug GEN3</h1>", "Shelly Plug GEN3"),
    ],
)
def test_page_name(path, page, expected):
    """The name comes from the first heading, cleaned up, with the generation added for Gen3 and later"""
    assert page_name(path, page) == expected


def issue(number, body, labels=("new device",)):
    """An issue as gh issue list returns it"""
    return {
        "number": number,
        "body": body,
        "labels": [{"name": label} for label in labels],
    }


def test_linking_issues():
    """New device issues that link the page are found, oldest first"""
    issues = [
        issue(30, f"See {URL} and more"),
        issue(20, f"[docs]({URL})"),
        issue(10, "No link"),
    ]
    assert linking_issues(PATH, issues) == [20, 30]


def test_linking_issues_needs_new_device_label():
    """Other issues that link the page, like enhancements, aren't linked"""
    assert linking_issues(PATH, [issue(1, URL, labels=("enhancement",))]) == []


def test_linking_issues_whole_page():
    """A page whose path starts another's (ShellyDimmerG4 and ShellyDimmerG4US) only matches itself"""
    issues = [issue(1, f"{DOCS_URL}gen2/Devices/Gen4/ShellyDimmerG4US")]
    assert linking_issues("gen2/Devices/Gen4/ShellyDimmerG4", issues) == []
    assert linking_issues("gen2/Devices/Gen4/ShellyDimmerG4US", issues) == [1]


def test_linking_issues_anchor_and_slash():
    """Links to a section of the page or with a trailing slash still count"""
    issues = [issue(1, f"{URL}#switch"), issue(2, f"{URL}/")]
    assert linking_issues(PATH, issues) == [1, 2]


def test_linking_issues_empty_body():
    """Issues with no body are skipped"""
    assert linking_issues(PATH, [issue(1, None)]) == []


def test_issue_states():
    """Open, completed, not planned, duplicate, and merged pull requests map to roadmap states"""
    issues = [
        {"number": 1, "state": "OPEN", "stateReason": None},
        {"number": 2, "state": "CLOSED", "stateReason": "COMPLETED"},
        {"number": 3, "state": "CLOSED", "stateReason": "NOT_PLANNED"},
        {"number": 4, "state": "CLOSED", "stateReason": "DUPLICATE"},
    ]
    assert issue_states(issues, [{"number": 5}]) == {
        1: "open",
        2: "completed",
        3: "not_planned",
        4: "not_planned",
        5: "completed",
    }


def test_new_issue_body():
    """The new issue links the device's page, which links it back on later runs, and the roadmap"""
    device = Device(PATH, "Shelly 1 Gen3")
    body = new_issue_body(device, 300)
    assert linking_issues(PATH, [issue(1, body)]) == [1]
    assert "#300" in body
    assert "not planned" in body


def test_max_new_issues():
    """A run opens a handful of issues at most"""
    assert 0 < MAX_NEW_ISSUES <= 10
