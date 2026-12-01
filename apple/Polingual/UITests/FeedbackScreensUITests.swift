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

    private func events(_ app: XCUIApplication) -> [String] {
        app.staticTexts["drillProbe"].label.split(separator: "|").map(String.init)
    }

    private func source(_ name: String) throws -> [String] {
        let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().appendingPathComponent("../../BucketKit/Sources/BucketKit/Polingual").standardized
        return try String(contentsOf: root.appendingPathComponent(name), encoding: .utf8).components(separatedBy: "\n").map { $0.trimmingCharacters(in: .whitespaces) }
    }

    private func pairWords(_ letter: String) throws -> [(key: String, say: String)] {
        for line in try source("SoundContrasts.swift") where line.contains("=") {
            let words = (line.components(separatedBy: "|").last ?? "").components(separatedBy: ";").map { $0.components(separatedBy: "=") }
            if words.allSatisfy({ $0.count == 3 }), words.map({ $0[0] }).joined(separator: "/") == letter { return words.map { ($0[0], $0[1]) } }
        }
        return try XCTUnwrap(nil, "No pair \(letter) in the data")
    }

    private func exampleWord(_ lang: String, _ letter: String) throws -> String {
        var inside = false
        for line in try source("LetterSoundsLatin.swift") {
            if line.hasSuffix("\"\"\"") && line.contains(":") { inside = line.hasPrefix("\"\(lang)\"") }
            let fields = line.components(separatedBy: "|")
            if inside, fields.first == letter, fields.count == 5 { return fields[3] }
        }
        return try XCTUnwrap(nil, "No \(lang) \(letter) in the data")
    }

    private func sounds(_ app: XCUIApplication) -> [String] {
        events(app).filter { $0.hasPrefix("tap") || $0.hasPrefix("auto") }
    }

    private func grade(_ kind: String, _ set: String, _ letter: String, end: Int, right: Bool) throws {
        let pair = kind == "minimal-pair"
        let app = launch(set, kind, ["-forceLetter", letter, "-drillClock", "0,6,13,16,\(end + 10)"])
        let check = app.buttons["Check"]
        XCTAssertTrue(check.waitForExistence(timeout: 60))
        sleep(2)
        let opening = sounds(app)
        let words = pair ? try pairWords(letter) : []
        let answer = pair ? try XCTUnwrap(words.first { opening.contains("auto:\($0.say)") }).key : letter
        let options = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH 'drill-option-'"))
        let wrong = options.matching(NSPredicate(format: "identifier != %@", "drill-option-\(answer)")).firstMatch.identifier
        let picks = right ? [wrong, "drill-option-\(answer)"] : ["drill-option-\(answer)", wrong]
        for pick in picks {
            app.buttons[pick].tap()
            sleep(1)
            XCTAssertEqual(sounds(app), opening, "A pick asked for a sound")
        }
        XCTAssertFalse(events(app).contains { $0.hasPrefix("announce:") })
        check.tap()
        XCTAssertTrue(app.buttons["Continue"].waitForExistence(timeout: 5))
        sleep(1)
        let expected: [String]
        if pair {
            let target = try XCTUnwrap(words.first { $0.key == answer }).say
            let other = try XCTUnwrap(words.first { "drill-option-\($0.key)" == wrong }).say
            expected = right ? ["tap:\(target)"] : ["tap-together:\(other)+\(target)", "tap:\(other)"]
        } else {
            expected = ["tap:\(try exampleWord("fr", letter))"]
        }
        XCTAssertEqual(Array(sounds(app).dropFirst(opening.count)), expected)
        let announced = events(app).filter { $0.hasPrefix("announce:") }
        XCTAssertEqual(announced.count, 1)
        XCTAssertEqual(announced.first == "announce:Right", right)
        app.buttons["Continue"].tap()
        let rating = right ? (end > 15 ? 2 : 3) : 1
        let rated = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label CONTAINS %@", "rated:"), object: app.staticTexts["drillProbe"])
        XCTAssertEqual(XCTWaiter().wait(for: [rated], timeout: 5), .completed)
        XCTAssertEqual(events(app).filter { $0.hasPrefix("rated:") }, ["rated:\(rating)"])
        app.terminate()
    }

    func testPairDrillSoundAndRating() throws {
        for end in [14, 16] { try grade("minimal-pair", "en:zh", "má/mǎ", end: end, right: true) }
    }

    func testLetterSoundDrillSoundAndRating() throws {
        for end in [14, 16] { try grade("letter-sound", "en:fr", "gn", end: end, right: true) }
    }

    func testPairDrillWrongPickSoundAndRating() throws {
        try grade("minimal-pair", "en:zh", "má/mǎ", end: 14, right: false)
    }

    func testLetterSoundDrillWrongPickSoundAndRating() throws {
        try grade("letter-sound", "en:fr", "gn", end: 14, right: false)
    }

    func testAlphabetStudyCardKeepsItsFlow() {
        let app = launch("en:el", "choose", ["-forceItem", "water"])
        XCTAssertTrue(app.buttons["Session options"].waitForExistence(timeout: 60))
        app.buttons["Session options"].tap()
        let alphabet = app.buttons["Greek alphabet"]
        XCTAssertTrue(alphabet.waitForExistence(timeout: 5))
        alphabet.tap()
        let got = app.buttons["Got it"]
        let check = app.buttons["Check"]
        let deadline = Date().addingTimeInterval(20)
        while !got.isHittable, !check.isHittable, Date() < deadline { usleep(300_000) }
        XCTAssertTrue(got.isHittable || check.isHittable)
        shoot(app, "alphabet")
    }

    func testPlacementCardKeepsItsFlow() {
        let app = XCUIApplication()
        app.launchArguments = ["-polingual.onboarded", "YES", "-polingualOpen", "-polingualOrientation", "portrait", "-startTab", "learn", "-openLang", "en:it:place", "-polingual.saveProgress", "NO", "-polingual.knownAskedOwners", "guest", "-AppleLanguages", "(en)"]
        app.launch()
        let skip = app.buttons["I do not know"]
        let italian = app.buttons.matching(NSPredicate(format: "label CONTAINS 'Italian'")).firstMatch
        XCTAssertTrue(app.buttons["Start from the first words"].waitForExistence(timeout: 60))
        italian.tap()
        app.buttons["Test my level"].tap()
        XCTAssertTrue(skip.waitForExistence(timeout: 20))
        shoot(app, "placement")
        skip.tap()
        XCTAssertTrue(app.staticTexts.matching(NSPredicate(format: "label BEGINSWITH 'Question 2'")).firstMatch.waitForExistence(timeout: 10))
    }

    func testLetterSprintKeepsOneTap() {
        let app = XCUIApplication()
        app.launchArguments = ["-polingual.onboarded", "YES", "-polingualOpen", "-polingualOrientation", "portrait", "-startTab", "learn", "-openLang", "en:es,fr,de:none", "-polingualDemo", "40", "-openGame", "letters", "-polingual.saveProgress", "NO", "-polingual.knownAskedOwners", "guest", "-reviewAskOff", "-reduceMotion", "-AppleLanguages", "(en)"]
        app.launch()
        XCTAssertTrue(app.staticTexts["playTitle"].waitForExistence(timeout: 60))
        let tile = app.buttons.matching(NSPredicate(format: "label MATCHES %@", "^\\p{L}{1,3}$")).firstMatch
        XCTAssertTrue(tile.waitForExistence(timeout: 20))
        XCTAssertFalse(app.buttons["Check"].exists)
        shoot(app, "sprint-start")
        XCTAssertFalse(app.buttons["Continue"].exists)
        tile.tap()
        XCTAssertTrue(app.buttons["Continue"].waitForExistence(timeout: 3))
        shoot(app, "sprint")
    }

    func testLetterQuizExampleOpensItsWordAfterCheck() throws {
        let app = launch("en:fr", "letter", ["-forceLetter", "gn"])
        let check = app.buttons["Check"]
        XCTAssertTrue(check.waitForExistence(timeout: 60))
        app.buttons["gn"].firstMatch.tap()
        XCTAssertFalse(app.buttons["Continue"].exists)
        check.tap()
        let example = app.buttons["tile-example-gn"]
        XCTAssertTrue(example.waitForExistence(timeout: 5))
        try XCTUnwrap(app.buttons.matching(identifier: "tile-example-gn").allElementsBoundByIndex.first { $0.label == "montagne" }).tap()
        XCTAssertTrue(app.buttons["Full detail"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.staticTexts["phraseText"].exists)
        shoot(app, "letter-word")
    }

    private func tapWord(_ word: String, in app: XCUIApplication) throws {
        XCTAssertTrue(app.links.firstMatch.waitForExistence(timeout: 60))
        let link = app.links.allElementsBoundByIndex.first { $0.isHittable && linkWord($0.label) == word }
        try XCTUnwrap(link, "No link for \(word) in \(app.links.allElementsBoundByIndex.map { "\($0.label) \($0.frame) \($0.isHittable)" })").tap()
    }

    private func linkWord(_ label: String) -> String {
        let word = label.components(separatedBy: "w=").last ?? label
        return (word.removingPercentEncoding ?? word).lowercased()
    }

    func testPhraseWordHasNoMeaningBeforeTheAnswer() throws {
        let app = launch("en:it", "reverse", ["-forceItem", "ph-one-moment"])
        try tapWord("aspetta", in: app)
        XCTAssertTrue(app.staticTexts["phraseText"].waitForExistence(timeout: 10))
        XCTAssertEqual(app.staticTexts["phraseText"].label, "aspetta un momento")
        XCTAssertFalse(app.staticTexts["phraseMeaning"].exists)
        XCTAssertFalse(app.buttons["Full detail"].exists)
        shoot(app, "phrase-sheet-before-answer")
    }

    func testPhraseWordShowsThePhraseMeaningAfterTheAnswer() throws {
        let app = launch("en:it", "reverse", ["-forceItem", "ph-one-moment", "-pickWrong"])
        try tapWord("aspetta", in: app)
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
        XCTAssertTrue(app.links["bucket-speak://en?w=wait"].waitForExistence(timeout: 60))
        XCTAssertTrue(app.links.matching(NSPredicate(format: "identifier BEGINSWITH 'bucket-speak://en?p='")).allElementsBoundByIndex.isEmpty)
        XCTAssertFalse(app.links.matching(NSPredicate(format: "identifier BEGINSWITH 'bucket-speak://it?p='")).allElementsBoundByIndex.isEmpty)
        let prompt = app.staticTexts.matching(NSPredicate(format: "label == 'wait a moment'")).allElementsBoundByIndex.max { $0.frame.height < $1.frame.height }
        try XCTUnwrap(prompt).coordinate(withNormalizedOffset: CGVector(dx: 0.12, dy: 0.5)).tap()
        XCTAssertTrue(app.buttons["Full detail"].waitForExistence(timeout: 10))
        XCTAssertFalse(app.staticTexts["phraseText"].exists)
    }

    private func reachContinue(_ set: String, _ name: String, _ flagName: String) {
        let app = launch(set, "choose", ["-forceItem", "ph-one-moment", "-pickWrong", "-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL"])
        let next = app.buttons["Continue"]
        XCTAssertTrue(next.waitForExistence(timeout: 60))
        XCTAssertFalse(next.isHittable)
        shoot(app, "\(name)-top")
        let report = app.staticTexts["Wrong translation?"]
        let flag = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@ AND identifier == ''", flagName)).firstMatch
        XCTAssertTrue(report.exists && flag.exists)
        XCTAssertFalse(report.frame.intersects(flag.frame), "\(report.frame) covers \(flag.frame)")
        let root = app.staticTexts.matching(NSPredicate(format: "label ==[c] 'English'")).firstMatch
        XCTAssertTrue(root.exists)
        XCTAssertLessThan(root.frame.height, 70, "The root label wraps: \(root.frame)")
        for _ in 0..<12 where !next.isHittable { app.swipeUp(velocity: .slow) }
        XCTAssertTrue(next.isHittable)
        shoot(app, "\(name)-end")
    }

    func testTallPhraseCardScrollsToContinue() {
        reachContinue("en:it", "phrase-largest", "Italian")
    }

    func testTallRightToLeftCardScrollsToContinue() {
        reachContinue("en:ar", "phrase-rtl-largest", "Arabic")
    }
}
