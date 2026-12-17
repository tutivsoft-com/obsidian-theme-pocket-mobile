"""Offline, synthetic theme checks. Supply host CSS on stdin, never redistribute it."""

import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
TABLE = (
    "<table><tr>"
    + "".join(f"<th>Station {i}</th>" for i in range(1, 16))
    + "</tr><tr>"
    + "".join(f"<td>{i * 12} km</td>" for i in range(1, 16))
    + "</tr></table>"
)
VIEWS = {
    "Reading": """<div class="markdown-rendered"><h2>Island trail</h2>
    <p>Follow the <mark>blue markers</mark> to <a href="#bay">North Bay</a>.</p>
    <ul><li>Harbour<ul><li>Old fort<ul><li>Beacon</li></ul></li></ul></li></ul>
    <label><input type="checkbox"> Pack binoculars</label></div>""",
    "Callouts": """<div class="markdown-rendered"><div class="callout"><div class="callout-title">Route notes</div>
    <div class="callout-content"><p>Start at the pier.</p>
    <details class="callout is-collapsible"><summary class="callout-title">Tide times</summary>
    <p>Low tide at 09:30</p></details></div></div></div>""",
    "Distances": f'<div class="markdown-rendered"><div class="el-table">{TABLE}</div><h4>Embedded route</h4><div class="table-wrapper">{TABLE}</div></div>',
    "Code": '<div class="markdown-rendered"><h3>Waypoints</h3><pre><code>const stops = ["Harbour", "Fort", "Beacon", "North Bay", "East Point", "Breakwater", "Lighthouse", "West Beach", "Cliffs", "Marina", "Lookout", "Headland"];</code></pre></div>',
    "Live Preview": f'<div class="markdown-source-view mod-cm6"><div class="cm-contentContainer"><div class="cm-content" contenteditable>Island trail</div></div><div class="cm-table-widget">{TABLE}</div></div>',
    "Source": '<textarea rows="5">## Island trail&#10;- [ ] Pack binoculars</textarea>',
    "Files": '<div class="nav-folder-title-content">Coastal walks and wildlife observations from the northern islands</div><hr><div class="nav-file-title-content">IslandTrailSurvey_September_NorthBay_EastPoint_WestBeach_ReturnViaHarbour.md</div>',
    "Search": '<label>Find notes<br><input type="search" placeholder="Search"></label><p id="result">Island trail</p>',
    "Menu": '<div class="menu"><button disabled>Replace</button> <button id="read">Reading view</button></div>',
    "Appearance": '<div class="modal"><h3>Pocket Mobile</h3><label>Base scheme <select><option>Light</option><option>Dark</option></select></label></div>',
}
LAYOUT = """
body {display:block; padding:12px; overflow:auto}
.workspace-leaf-content {display:block; padding:4px; height:auto}
body .workspace-leaf-content .view-header {display:flex !important; justify-content:space-between; height:auto; margin-bottom:16px}
table {white-space:nowrap}
th,td {padding:9px}
.menu,.modal,.mobile-toolbar {position:static;display:flex;flex-wrap:wrap;max-width:100%;height:auto;padding:12px;gap:8px}
textarea {width:100%;height:130px}
.mobile-toolbar .clickable-icon {width:var(--toolbar-option-width)}
.markdown-source-view.mod-cm6,.cm-contentContainer,.cm-content {display:block; height:auto; min-height:36px}
.cm-contentContainer > .cm-content {flex:1 1 auto !important; width:100%;margin:12px 0}
body:not(.is-mobile) :is(.el-table,.table-wrapper,.cm-table-widget) {overflow:auto}
"""


def exercise(page, name, device, mode, css):
    mobile = device != "desktop"
    classes = f"is-mobile is-{device}" if mobile else ""
    toolbar = (
        '<div class="mobile-toolbar"><button class="clickable-icon">B</button></div>'
        if mobile and name == "Source"
        else ""
    )
    page.set_content(f"""<!doctype html><body class="show-view-header theme-{mode} {classes}">
    <div class="workspace-leaf-content"><div class="view-header"><b>{name}</b>
    <button class="clickable-icon" aria-label="Options" popovertarget="options">•••</button></div>
    <div popover id="options">Pocket Mobile</div>{VIEWS[name]}{toolbar}</div>""")
    page.add_style_tag(content=css)
    loc = page.locator
    page.evaluate("""() => {
        const search = document.querySelector('input[type=search]');
        if (search) search.oninput = () => document.querySelector('#result').textContent =
            'Island trail'.includes(search.value) ? 'Island trail' : 'No matches found';
        const bold = document.querySelector('.mobile-toolbar button');
        if (bold) bold.onclick = () => {
            const field = document.querySelector('textarea');
            field.setRangeText('**' + field.value + '**', 0, field.value.length);
        };
    }""")
    header = loc(".view-header button")
    header.hover()
    header.click()
    assert loc("#options").is_visible()
    page.keyboard.press("Escape")
    assert not loc("#options").is_visible()
    if mobile:
        for button in loc(".clickable-icon").all():
            box = button.bounding_box()
            assert min(box["width"], box["height"]) >= 44, box
    if name == "Files" and mobile:
        for item in loc(".nav-file-title-content,.nav-folder-title-content").all():
            assert item.evaluate("e=>e.clientWidth>0 && e.scrollWidth<=e.clientWidth")
    if name == "Reading":
        loc("a").click()
        assert page.evaluate("location.hash") == "#bay"
        loc("input").check()
        assert loc("input").is_checked()
    elif name == "Callouts":
        for opened in (True, False, True):
            loc("summary").click()
            assert loc("details p").is_visible() == opened
        if mobile:
            assert loc("summary").bounding_box()["height"] >= 44
    elif name == "Live Preview":
        loc(".cm-content").fill("North Bay survey")
        if mobile:
            assert (
                loc(".cm-content").evaluate("e=>getComputedStyle(e).paddingLeft")
                == "8px"
            )
    elif name == "Source":
        loc("textarea").select_text()
        if mobile:
            button = loc(".mobile-toolbar button")
            assert button.bounding_box()["width"] == (44 if device == "phone" else 50)
            button.click()
            assert loc("textarea").input_value().startswith("**##")
            loc("textarea").select_text()
    elif name == "Search":
        for query in ("Island", "Absent", "", "Absent"):
            loc("input").fill(query)
            assert loc("#result").inner_text() == (
                "No matches found" if query == "Absent" else "Island trail"
            )
    elif name == "Menu":
        assert loc("button[disabled]").is_disabled()
        loc("#read").click()
    elif name == "Appearance":
        for choice in ("light", "dark", mode):
            loc("select").select_option(label=choice.title())
            page.evaluate(
                "(c)=>document.body.className=document.body.className.replace(/theme-\\w+/,'theme-'+c)",
                choice,
            )
            assert (
                page.evaluate(
                    "getComputedStyle(document.body).getPropertyValue('--text-normal').trim()"
                )
                == {"dark": "#eef5ff", "light": "#15243b"}[choice]
            )
    if name in ("Menu", "Appearance", "Search"):
        header.focus()
        page.keyboard.press("Tab")
        target = {"Menu": "#read", "Appearance": "select", "Search": "input"}[name]
        assert loc(target).evaluate("e=>e.matches(':focus-visible')")
        assert (
            page.evaluate("getComputedStyle(document.activeElement).outlineWidth")
            == "2px"
        )
    if mobile:
        for area in loc(".el-table,.table-wrapper,.cm-table-widget,pre").all():
            assert area.evaluate("e=>{e.scrollLeft=130;return e.scrollLeft>0}")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), name


def main():
    host = sys.stdin.buffer.read().decode("utf-8-sig")
    assert "--toolbar-option-width" in host, "Supply Obsidian app.css on stdin"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=True, reduced_motion="reduce")
        page.set_default_timeout(2000)
        for folder in (ROOT, ROOT / "next-release"):
            css = host + LAYOUT + (folder / "theme.css").read_text()
            for device, width, height in (
                ("desktop", 900, 650),
                ("phone", 320, 460),
                ("phone", 760, 390),
                ("tablet", 780, 780),
            ):
                frames = []
                for i, name in enumerate(VIEWS):
                    for mode in ("light", "dark"):
                        page.set_viewport_size({"width": width, "height": height})
                        exercise(page, name, device, mode, css)
                        if (
                            folder != ROOT
                            and width in (320, 900)
                            and mode == ("dark" if i % 2 else "light")
                        ):
                            frames.append(Image.open(BytesIO(page.screenshot())))
                print(folder.name, device, width, "20 passed")
                if frames and len(sys.argv) == 2:
                    sheet = Image.new("RGB", (width * 2, height * 5))
                    for j, frame in enumerate(frames):
                        sheet.paste(frame, (width * (j % 2), height * (j // 2)))
                    sheet.save(Path(sys.argv[1]) / f"{device}.webp", quality=88)
        browser.close()


if __name__ == "__main__":
    main()
