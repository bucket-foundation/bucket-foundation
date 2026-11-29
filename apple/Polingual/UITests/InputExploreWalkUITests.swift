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

    private func onboardAsEnglishSpeaker() {
        app.launch()
        answerPrompts()
        XCTAssertTrue(app.buttons["Get started"].waitForExistence(timeout: 60))
        shot("first-launch")
        tap(app.buttons["Get started"], "heard-about")
        tap(app.buttons["heard-friend"], "languages-you-speak")
        tap(app.buttons["Continue"], "choose-languages")
        tap(app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", "Romance")).firstMatch, "preset-picked")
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

    private func createSet(_ names: [String]) -> Bool {
        tap(app.buttons.matching(NSPredicate(format: "label CONTAINS %@", "New set")).firstMatch, "new-set")
        for name in names { tap(app.buttons.matching(NSPredicate(format: "label == %@", name)).firstMatch, "picked-\(name)") }
        tap(app.buttons["Create my set"], "create-tapped")
        if app.buttons["Create my set"].waitForNonExistence(timeout: 10) == false || signInShown {
            shot("BLOCKED-set-not-created")
            XCTFail("The set was not created; a guest who already has a set must sign in first")
            return false
        }
        shot("set-created")
        for _ in 0..<3 where !app.buttons["input-entry"].exists {
            let back = app.navigationBars.buttons.firstMatch
            if back.exists && back.isHittable { back.tap() }
        }
        return true
    }

    private var signInShown: Bool {
        app.buttons.matching(NSPredicate(format: "label CONTAINS[c] %@", "Sign in with Apple")).firstMatch.exists || app.textFields["Email"].exists
    }

    private func explore(_ names: [String], _ codes: [String]) throws {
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
        guard createSet(names) else { return }
        for code in codes {
            tap(app.buttons["input-entry"], "read-with-help-\(code)")
            tap(app.buttons["input-lang-\(code)"], "levels-\(code)")
            tap(app.buttons["input-level-starter"], "sets-\(code)")
            tap(app.buttons["input-set"].firstMatch, "set-\(code)")
            tap(app.buttons["input-word"].firstMatch, "word-\(code)")
            XCTAssertTrue(app.staticTexts["input-meaning"].waitForExistence(timeout: 5))
            tap(app.buttons["input-close"], "closed-\(code)")
            for _ in 0..<4 where !app.buttons["input-entry"].exists { app.navigationBars.buttons.firstMatch.tap() }
        }
    }

    func testSpanishOnlySetMadeInLearn() throws {
        walk = "es"
        onboardAsEnglishSpeaker()
        try explore(["Spanish"], ["es"])
    }

    func testFiveLanguageSetMadeInLearn() throws {
        walk = "five"
        onboardAsEnglishSpeaker()
        try explore(["German", "Dutch", "Italian", "Spanish", "French"], ["de", "nl", "it", "es", "fr"])
    }
}
