"""Exercise the actual local site. Needs Chrome and the running MQV server."""

import os, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.environ.get("MQV_URL", "http://127.0.0.1:8764/")
out = Path(os.environ.get("MQV_SCREENSHOTS", tempfile.mkdtemp()))
out.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    p = browser.new_page(viewport=dict(width=1420, height=940))
    p.set_default_timeout(4500)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda m: print(m.text[:120]) if m.type == "error" else None)
    p.goto(base)
    p.wait_for_selector("#plot")

    def snap(name):
        p.screenshot(path=out / (name + ".png"))

    def check():
        assert not errors, errors
        assert p.locator("#toast").is_hidden(), p.locator("#toast").inner_text()
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def go(i):
        p.locator(f'nav [data-go="{i}"]').click()

    snap("desktop")
    check()
    p.locator("#plot").hover()
    assert p.locator("output").is_visible()
    p.click("#theme")
    p.click('[data-lang="en"]')
    for i in range(11):
        go(i)
        check()
    go(10)
    p.click('[data-pf="zero"]')
    expect(p.locator("#pfResult")).to_contain_text("30°")
    p.click('[data-pf="complex"]')
    expect(p.locator("#pfResult")).to_contain_text("0.5j")
    p.fill("#pfTarget", "0")
    assert not p.locator("#pfSave").count()
    p.click("#pfRun")
    expect(p.locator("#pfResult")).to_contain_text("30°")
    with p.expect_download() as dl:
        p.click("#pfSave")
    assert not dl.value.failure()
    p.click('[data-pf="arc"]')
    p.wait_for_selector("#pfSave")
    p.wait_for_selector(".pf-graph svg")
    snap("pfaffian")
    p.locator("#pfResult").screenshot(path=out / "profile.png")
    go(4)
    p.click("#phaseLoad")
    expect(p.locator("#phaseBox")).to_contain_text("82.623369")
    go(0)
    p.select_option("#example", "limit")
    expect(p.locator("#globalWindow .tag")).to_have_text("FAIL")
    p.select_option("#example", "random")
    p.wait_for_selector("#channelLoss")
    expect(p.locator("#globalWindow")).to_have_count(0)
    go(10)
    p.click('[data-pf="sector"]')
    expect(p.locator("#pfResult")).to_contain_text("80")
    go(0)
    p.select_option("#example", "extremal")
    expect(p.locator("#globalWindow .tag")).to_have_text("PASS")
    go(1)
    p.click("#compare")
    p.wait_for_selector("#differences .num")
    expect(p.locator("#differences")).to_contain_text("0.19245")
    p.click("#run")
    p.wait_for_selector("#plot")
    go(2)
    p.click("#run")
    p.wait_for_selector("#plot")
    go(3)
    p.fill("#p1", "7/54")
    p.fill("#p2", "90/972")
    p.check("#pure")
    p.click("#run")
    p.wait_for_selector('a[data-rule="conjecture"]')
    snap("light")
    go(7)
    p.fill("#find", "complex_max")
    assert p.locator("details:visible").count() >= 1
    go(6)
    p.fill("#steps", "5")
    p.select_option("#method", "compare")
    p.click("#search")
    p.wait_for_selector('[data-use="1"]')
    with p.expect_download() as dl:
        p.click('[data-lean="0"]')
    dl.value.save_as(out / "Candidate.lean")
    p.click('[data-use="0"]')
    p.wait_for_selector("#plot")
    go(9)
    for fmt in ["pdf", "md", "tex", "json", "csv"]:
        with p.expect_download() as dl:
            p.click(f'[data-report="{fmt}"]')
        assert dl.value.failure() is None
    go(1)
    p.select_option("#kind", "pairs")
    p.set_input_files(
        "#vector",
        dict(name="amp.csv", mimeType="text/csv", buffer=b"3,1,1,1,1,1,1,1,1,1"),
    )
    expect(p.locator("#amp")).to_have_value("[3,1,1,1,1,1,1,1,1,1]")
    p.check("#normalize")
    p.click("#run")
    p.wait_for_selector("#plot")
    p.click("#theme")
    p.click('[data-lang="de"]')
    p.set_viewport_size(dict(width=390, height=844))
    snap("mobile")
    for i in range(11):
        p.click("#menu")
        go(i)
        check()
    p.click('[data-pf="zero"]')
    expect(p.locator("#pfResult")).to_contain_text("30°")
    check()
    snap("pfaffian-mobile")
    print("OK 11 pages, responsive, import, lab, 5 exports, projection and Lean vector")
    browser.close()
