import XCTest

@MainActor
final class InputExploreWalkUITests: XCTestCase {
    private var app: XCUIApplication!
    private var step = 0

    override func setUp() async throws {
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
        if codes.count == 1 { openNextPart(codes[0]) }
        for code in codes {
            tap(app.buttons["input-entry"], "read-with-help-\(code)")
            let row = app.buttons["input-lang-\(code)"]
            XCTAssertTrue(row.waitForExistence(timeout: 20))
            waitForLoad()
            let beta = row.label.contains("Beta")
            tap(row, "levels-\(code)")
            waitForLoad()
            let coverage = app.staticTexts["input-starter-coverage"]
            XCTAssertTrue(coverage.waitForExistence(timeout: 20))
            XCTAssertNotNil(coverage.label.range(of: "^Starter coverage [0-9]{1,3}%$", options: .regularExpression))
            XCTAssertEqual(app.staticTexts["input-beta"].exists, beta)
            readSet(app.buttons["input-level-starter"], "starter-\(code)", beta: beta)
            let band = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@", "input-level-band-")).firstMatch
            readSet(band, "band-\(code)", beta: beta)
            back(to: app.buttons["input-entry"])
        }
    }

    private func openNextPart(_ code: String) {
        tap(app.buttons["input-entry"], "parts-languages")
        tap(app.buttons["input-lang-\(code)"], "parts-levels")
        tap(app.buttons["input-level-band-8000"], "parts-first")
        waitForLoad()
        let part = app.staticTexts["input-part"]
        XCTAssertTrue(part.waitForExistence(timeout: 20))
        XCTAssertTrue(part.label.hasPrefix("Part 1 of "))
        tap(app.buttons["input-next"], "parts-next")
        waitForLoad()
        XCTAssertTrue(part.label.hasPrefix("Part 2 of "))
        let set = app.buttons["input-set"].firstMatch
        XCTAssertTrue(set.waitForExistence(timeout: 60))
        XCTAssertTrue(set.label.contains("Sentence set"))
        XCTAssertTrue(app.buttons["input-previous"].isEnabled)
        back(to: app.buttons["input-entry"])
    }

    private func waitForLoad() {
        let loading = app.descendants(matching: .any).matching(identifier: "input-loading").firstMatch
        XCTAssertTrue(loading.waitForNonExistence(timeout: 60), "still loading")
        noFailure()
    }

    private func noFailure() {
        for id in ["input-offline", "input-error", "input-empty"] {
            XCTAssertFalse(app.staticTexts[id].exists, id)
        }
        XCTAssertFalse(app.staticTexts.matching(NSPredicate(format: "label CONTAINS[c] %@", "story")).firstMatch.exists)
    }

    private func back(to target: XCUIElement) {
        for _ in 0..<5 where !target.exists { app.navigationBars.buttons.firstMatch.tap() }
        XCTAssertTrue(target.waitForExistence(timeout: 5))
    }

    private func reveal(_ e: XCUIElement, _ name: String) {
        for _ in 0..<8 where !e.exists { app.swipeUp() }
        XCTAssertTrue(e.exists, name)
    }

    private func readSet(_ level: XCUIElement, _ name: String, beta: Bool) {
        tap(level, "sets-\(name)")
        let set = app.buttons["input-set"].firstMatch
        XCTAssertTrue(set.waitForExistence(timeout: 60), "no sets for \(name)")
        waitForLoad()
        XCTAssertTrue(set.label.contains("Sentence set"))
        XCTAssertEqual(app.staticTexts["input-beta"].exists, beta)
        tap(set, "set-\(name)")
        XCTAssertTrue(app.staticTexts["Sentence set"].waitForExistence(timeout: 10))
        XCTAssertEqual(app.staticTexts["input-beta"].exists, beta)
        noFailure()
        readMeaning(name)
        let source = app.buttons["input-source"]
        reveal(source, "source row")
        XCTAssertTrue(source.label.contains("Source: Tatoeba") && source.label.contains("Licence: "))
        tap(source, "source-\(name)")
        reveal(app.staticTexts["input-credit-source"].firstMatch, "source")
        reveal(app.descendants(matching: .any).matching(identifier: "input-credit-license").firstMatch, "licence")
        reveal(app.staticTexts.matching(NSPredicate(format: "identifier == %@ AND label CONTAINS %@", "input-credit-bundle", "wordfreq")).firstMatch, "wordfreq credit")
        XCTAssertFalse(app.staticTexts["input-credit-unknown"].exists)
        shot("credits-\(name)")
        let close = app.buttons["input-source-close"]
        reveal(close, "close credits")
        tap(close, "closed-credits-\(name)")
        XCTAssertTrue(close.waitForNonExistence(timeout: 5))
        back(to: app.buttons["input-level-starter"])
    }

    private func readMeaning(_ name: String) {
        let words = app.buttons.matching(identifier: "input-word")
        XCTAssertTrue(words.firstMatch.waitForExistence(timeout: 10))
        XCTAssertGreaterThan(words.count, 3)
        for i in 0..<words.count {
            let word = words.element(boundBy: i)
            for _ in 0..<4 where !word.isHittable { app.swipeUp() }
            XCTAssertTrue(word.label.contains { $0.isLetter })
            word.tap()
            XCTAssertTrue(app.buttons["input-close"].waitForExistence(timeout: 10))
            let meaning = app.staticTexts["input-meaning"]
            let found = meaning.exists
            if found {
                XCTAssertEqual(meaning.label, "Sentence meaning in English")
                XCTAssertTrue((meaning.value as? String ?? "").contains { $0.isLetter })
                shot("meaning-\(name)")
            } else {
                XCTAssertTrue(app.staticTexts["input-no-meaning"].exists)
            }
            let close = app.buttons["input-close"]
            for _ in 0..<3 where !close.isHittable { app.swipeUp() }
            close.tap()
            XCTAssertTrue(close.waitForNonExistence(timeout: 5))
            if found { return }
        }
        XCTFail("no sentence meaning in \(name)")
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
