import XCTest

@MainActor
final class FeedbackScreensUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    private func launch(_ set: String, _ kind: String, _ extra: [String] = []) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-polingual.onboarded", "YES", "-polingualOpen", "-polingualOrientation", "portrait", "-startTab", "learn", "-openLang", "\(set):study", "-forceKind", kind, "-polingual.saveProgress", "NO", "-polingual.knownAskedOwners", "guest", "-AppleLanguages", "(en)"] + extra
        app.launch()
        return app
    }

    private func shoot(_ app: XCUIApplication, _ name: String) {
        let shot = XCTAttachment(screenshot: app.screenshot())
        shot.name = name
        shot.lifetime = .keepAlways
        add(shot)
    }

    private func assertSame(_ a: CGRect, _ b: CGRect) {
        XCTAssertEqual(a.minX, b.minX, accuracy: 1)
        XCTAssertEqual(a.minY, b.minY, accuracy: 1)
        XCTAssertEqual(a.width, b.width, accuracy: 1)
        XCTAssertEqual(a.height, b.height, accuracy: 1)
    }

    private func runDrill(_ app: XCUIApplication, glossHidden: Bool) {
        let check = app.buttons["Check"]
        XCTAssertTrue(check.waitForExistence(timeout: 60))
        XCTAssertFalse(check.isEnabled)
        let options = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH 'drill-option-'"))
        let first = options.element(boundBy: 0)
        let second = options.element(boundBy: 1)
        let label = second.label
        let tile = second.frame
        let place = check.frame
        first.tap()
        XCTAssertTrue(first.isSelected)
        XCTAssertTrue(check.isEnabled)
        second.tap()
        XCTAssertTrue(second.isSelected)
        XCTAssertFalse(first.isSelected)
        XCTAssertEqual(second.label, label)
        XCTAssertFalse(app.buttons["Continue"].exists)
        XCTAssertFalse(app.buttons["Hear them again"].exists)
        assertSame(check.frame, place)
        assertSame(second.frame, tile)
        shoot(app, "drill-picked")
        check.tap()
        let next = app.buttons["Continue"]
        XCTAssertTrue(next.waitForExistence(timeout: 5))
        assertSame(next.frame, place)
        assertSame(second.frame, tile)
        if glossHidden { XCTAssertNotEqual(second.label, label) }
        shoot(app, "drill-checked")
        next.tap()
        XCTAssertTrue(check.waitForExistence(timeout: 10))
        XCTAssertFalse(check.isEnabled)
    }

    func testPairDrillChecksBeforeItGrades() {
        runDrill(launch("en:zh", "minimal-pair"), glossHidden: false)
    }

    func testLetterSoundDrillChecksBeforeItGrades() {
        runDrill(launch("en:fr", "letter-sound", ["-forceLetter", "gn"]), glossHidden: true)
    }

    func testLetterQuizExampleOpensItsWordAfterCheck() {
        let app = launch("en:fr", "letter", ["-forceLetter", "gn"])
        let check = app.buttons["Check"]
        XCTAssertTrue(check.waitForExistence(timeout: 60))
        app.buttons["gn"].firstMatch.tap()
        XCTAssertFalse(app.buttons["tile-example-gn"].exists)
        check.tap()
        let example = app.buttons["tile-example-gn"]
        XCTAssertTrue(example.waitForExistence(timeout: 5))
        example.tap()
        XCTAssertTrue(app.buttons["Full detail"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.staticTexts["phraseText"].exists)
        shoot(app, "letter-word")
    }

    private func tapWord(_ word: String, in app: XCUIApplication) throws {
        XCTAssertTrue(app.links.firstMatch.waitForExistence(timeout: 60))
        let link = app.links.allElementsBoundByIndex.first { $0.isHittable && linkWord($0.label) == word }
        try XCTUnwrap(link, "No link for \(word)").tap()
    }

    private func linkWord(_ label: String) -> String {
        let word = label.components(separatedBy: "w=").last ?? label
        return (word.removingPercentEncoding ?? word).lowercased()
    }

    func testPhraseWordHasNoMeaningBeforeTheAnswer() throws {
        let app = launch("en:it", "reverse", ["-forceItem", "ph-one-moment"])
        try tapWord("momento", in: app)
        XCTAssertTrue(app.staticTexts["phraseText"].waitForExistence(timeout: 10))
        XCTAssertEqual(app.staticTexts["phraseText"].label, "aspetta un momento")
        XCTAssertFalse(app.staticTexts["phraseMeaning"].exists)
        XCTAssertFalse(app.buttons["Full detail"].exists)
    }

    func testPhraseWordShowsThePhraseMeaningAfterTheAnswer() throws {
        let app = launch("en:it", "reverse", ["-forceItem", "ph-one-moment", "-pickWrong"])
        try tapWord("momento", in: app)
        XCTAssertTrue(app.staticTexts["phraseMeaning"].waitForExistence(timeout: 10))
        XCTAssertEqual(app.staticTexts["phraseMeaning"].label, "wait a moment")
        XCTAssertFalse(app.buttons["Full detail"].exists)
        shoot(app, "phrase-sheet")
    }

    func testAnswerRowWordShowsThePhraseMeaning() {
        let app = launch("en:es,it,nl", "choose", ["-forceItem", "ph-one-moment", "-pickWrong"])
        let row = app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH 'aspetta un momento, Italian'")).firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 60))
        row.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: 73, dy: 36)).tap()
        XCTAssertTrue(app.staticTexts["phraseMeaning"].waitForExistence(timeout: 10))
        XCTAssertEqual(app.staticTexts["phraseText"].label, "aspetta un momento")
        XCTAssertEqual(app.staticTexts["phraseMeaning"].label, "wait a moment")
        XCTAssertFalse(app.buttons["Full detail"].exists)
    }

    func testRootPromptWordKeepsItsWordSheet() throws {
        let app = launch("en:it", "choose", ["-forceItem", "ph-one-moment", "-pickWrong"])
        try tapWord("moment", in: app)
        XCTAssertTrue(app.buttons["Full detail"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.staticTexts["phraseText"].exists)
    }

    private func reachContinue(_ set: String, _ name: String) {
        let app = launch(set, "choose", ["-forceItem", "ph-one-moment", "-pickWrong", "-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL"])
        let next = app.buttons["Continue"]
        XCTAssertTrue(next.waitForExistence(timeout: 60))
        XCTAssertFalse(next.isHittable)
        shoot(app, "\(name)-top")
        for _ in 0..<12 where !next.isHittable { app.swipeUp(velocity: .slow) }
        XCTAssertTrue(next.isHittable)
        shoot(app, "\(name)-end")
    }

    func testTallPhraseCardScrollsToContinue() {
        reachContinue("en:fr,es,nl,it", "phrase-largest")
    }

    func testTallRightToLeftCardScrollsToContinue() {
        reachContinue("en:ar", "phrase-rtl-largest")
    }
}
