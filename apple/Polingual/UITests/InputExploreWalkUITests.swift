import XCTest

@MainActor
final class InputExploreWalkUITests: XCTestCase {
    private var app: XCUIApplication!
    private var step = 0

    override func setUp() {
        continueAfterFailure = false
        app = XCUIApplication()
        XCTAssertTrue(app.launchArguments.isEmpty)
    }

    private func shot(_ name: String) {
        Thread.sleep(forTimeInterval: 2)
        step += 1
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = String(format: "%@-%02d-%@", walk, step, name)
        a.lifetime = .keepAlways
        add(a)
    }

    private var walk = ""

    private func tap(_ e: XCUIElement, _ name: String, timeout: TimeInterval = 20) {
        XCTAssertTrue(e.waitForExistence(timeout: timeout), name)
        for _ in 0..<8 where !e.isHittable { app.swipeUp() }
        e.tap()
        shot(name)
    }

    private func answerPrompts() {
        let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        let decline = springboard.buttons["Ask App Not to Track"]
        if decline.waitForExistence(timeout: 8) {
            shot("tracking-prompt")
            decline.tap()
        }
        for owner in [springboard, app!] {
            let cancel = owner.alerts.buttons["Cancel"]
            if cancel.waitForExistence(timeout: 3) {
                shot("apple-account-prompt")
                cancel.tap()
            }
        }
        for label in ["Not now", "Not Now"] {
            let b = app.buttons[label]
            if b.waitForExistence(timeout: 3) {
                shot("prompt-\(label)")
                b.tap()
            }
        }
    }

    private func startOnboarding(speaks: [String]) {
        app.launch()
        answerPrompts()
        XCTAssertTrue(app.buttons["Get started"].waitForExistence(timeout: 60))
        shot("first-launch")
        tap(app.buttons["Get started"], "heard-about")
        tap(app.buttons["heard-friend"], "languages-you-speak")
        for name in speaks { tap(app.buttons.matching(NSPredicate(format: "label CONTAINS %@", name)).firstMatch, "speaks-\(name)") }
        tap(app.buttons["Continue"], "choose-languages")
    }

    private func finishOnboarding() {
        tap(app.buttons["Continue"], "reason")
        tap(app.buttons["quiz-travel"], "level")
        tap(app.buttons["quiz-new"], "motivation")
        tap(app.buttons["Continue"], "minutes")
        tap(app.buttons["quiz-10"], "practice-time")
        tap(app.buttons["quiz-evening"], "deadline")
        tap(app.buttons["quiz-quarter"], "plan")
        tap(app.buttons["Continue"], "first-word")
        tap(app.buttons["Start learning"], "after-onboarding")
        Thread.sleep(forTimeInterval: 12)
        shot("after-setup")
    }

    private func explore(_ codes: [String]) throws {
        for _ in 0..<4 {
            answerPrompts()
            let close = app.buttons["Close"]
            if close.exists && close.isHittable {
                shot("plans-sheet")
                close.tap()
            } else { break }
        }
        shot("before-learn")
        tap(app.tabBars.buttons["Learn"].firstMatch, "learn-tab", timeout: 30)
        if app.buttons["unlockLessons"].waitForExistence(timeout: 5) {
            shot("BLOCKED-learn-needs-subscription")
            XCTFail("Learn needs a subscription, so this walk did not reach Explore")
            return
        }
        for code in codes {
            tap(app.buttons["input-entry"], "read-with-help-\(code)")
            tap(app.buttons["input-lang-\(code)"], "levels-\(code)")
            tap(app.buttons["input-level-starter"], "sets-\(code)")
            tap(app.buttons["input-set"].firstMatch, "set-\(code)")
            tap(app.buttons["input-word"].firstMatch, "word-\(code)")
            XCTAssertTrue(app.staticTexts["input-meaning"].waitForExistence(timeout: 5))
            tap(app.buttons["input-close"], "closed-\(code)")
            for _ in 0..<4 { app.navigationBars.buttons.firstMatch.tap() }
        }
    }

    func testSpanishOnlyForAPortugueseSpeaker() throws {
        walk = "es"
        startOnboarding(speaks: ["Portuguese"])
        tap(app.buttons["Iberian"], "spanish-only-picked")
        finishOnboarding()
        try explore(["es"])
    }

    func testFiveLanguages() throws {
        walk = "five"
        startOnboarding(speaks: [])
        guard app.buttons["German"].exists, app.buttons["Dutch"].exists else {
            shot("BLOCKED-no-way-to-pick-these-five")
            XCTFail("Onboarding offers preset groups only; custom sets are inside Learn")
            return
        }
        for name in ["German", "Dutch", "Italian", "Spanish", "French"] { tap(app.buttons[name], "picked-\(name)") }
        finishOnboarding()
        try explore(["de", "nl", "it", "es", "fr"])
    }
}
