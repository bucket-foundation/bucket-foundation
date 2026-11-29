import XCTest

@MainActor
final class LessonCountUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    func testLanguageCardCountsLessonsLeft() {
        let app = XCUIApplication()
        app.launchArguments = ["-polingual.onboarded", "YES", "-polingualOpen", "-startTab", "today", "-openLang", "en:es,fr,de:none", "-polingual.saveProgress", "NO", "-AppleLanguages", "(en)"]
        app.launch()
        let caption = app.staticTexts.matching(NSPredicate(format: "label MATCHES %@", "^[0-9]+ lessons? left · [0-9]+ words$")).firstMatch
        XCTAssertTrue(app.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "Day")).firstMatch.waitForExistence(timeout: 60))
        for _ in 0..<8 where !caption.isHittable {
            app.swipeUp(velocity: .slow)
        }
        XCTAssertTrue(caption.isHittable)
        if let dir = ProcessInfo.processInfo.environment["GAME_SHOTS"] {
            try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: dir).appendingPathComponent("today-lessons-left.png"))
        }
    }
}
