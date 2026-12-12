from playwright.sync_api import sync_playwright
import os, shutil
from pathlib import Path

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    for width in (390, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        for route in ("", "research", "about", "detect"):
            page.goto("http://localhost:5173/" + route)
            page.wait_for_selector("h1")
            if route == "research":
                page.wait_for_selector(".recharts-surface")
            assert page.evaluate("document.body.scrollWidth<=innerWidth"), route
            print(width, route, page.locator("h1").inner_text()[:22])
            if route == "":
                page.get_by_label("Toggle theme").click()
    if page.request.get("http://localhost:5173/health").json()["ready"]:
        page.get_by_text("Model ready").wait_for()
        for case in ("SB0123", "SB0725", "SB0035", "SB0027", "SB0188"):
            f = next(Path("../research_assets/test/test/images").glob(case + "_*.jpg"))
            page.locator("input[type=file]").set_input_files(str(f))
            with page.expect_response("**/api/predict", timeout=30000) as response:
                page.get_by_text("Detect Speed Breaker", exact=True).click()
            data = response.value.json()
            print(
                case,
                data["count"],
                data["inference_ms"],
                [round(d["confidence"], 4) for d in data["detections"]],
            )
            page.get_by_alt_text("E4 detection output").wait_for()
            if not data["count"]:
                page.get_by_text("No speed breaker detected", exact=False).wait_for()
            with page.expect_download() as download:
                page.get_by_text("Download annotated image").click()
            assert download.value.path().read_bytes()[:2] == bytes.fromhex("ffd8")
            page.get_by_text("Reset").click()
            page.locator("img").first.wait_for(state="detached")
        assert not errors, errors
        browser.close()
        print("Online integration OK")
        raise SystemExit
    page.get_by_text("Offline", exact=False).wait_for(timeout=6000)
    page.locator("input[type=file]").set_input_files(
        str(next(Path("../research_assets/test/test/images").glob("*.jpg")))
    )
    page.wait_for_selector("img")
    page.route("**/api/predict", lambda r: (page.wait_for_timeout(300), r.continue_()))
    page.get_by_text("Detect Speed Breaker", exact=True).click()
    page.get_by_text("Processing…").wait_for(timeout=3000)
    page.get_by_role("alert").wait_for(timeout=5000)
    assert "offline" in page.get_by_role("alert").inner_text()
    page.get_by_text("Reset").click()
    page.locator("img").wait_for(state="detached", timeout=3000)
    assert not errors, errors
    print("Offline integration OK")
    browser.close()
