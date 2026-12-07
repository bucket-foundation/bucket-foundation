import XCTest

@MainActor
final class UnitOpenUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    func testLockedUnitsSayWhatOpensThem() {
        let app = XCUIApplication()
        app.launchArguments = ["-polingual.onboarded", "YES", "-polingualOpen", "-polingualOrientation", "portrait", "-startTab", "learn", "-openLang", "en:de,nl,sv:system", "-polingualDemo", "30", "-polingual.saveProgress", "NO", "-polingual.knownAskedOwners", "guest", "-reviewAskOff", "-AppleLanguages", "(en)"]
        app.launch()
        XCTAssertTrue(app.buttons["Study"].waitForExistence(timeout: 60))
        let next = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'unit.' AND label CONTAINS 'more to open'")).firstMatch
        var swipes = 0
        while !(next.exists && next.isHittable), swipes < 25 {
            app.swipeUp(velocity: .slow)
            swipes += 1
        }
        XCTAssertTrue(next.isHittable)
        XCTAssertFalse(app.staticTexts["locked"].exists)
        shoot(app, "next-unit")
        app.swipeUp(velocity: .slow)
        XCTAssertTrue(app.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS 'after unit'")).firstMatch.exists)
        shoot(app, "later-units")
    }

    private func shoot(_ app: XCUIApplication, _ name: String) {
        let shot = XCTAttachment(screenshot: app.screenshot())
        shot.name = name
        shot.lifetime = .keepAlways
        add(shot)
    }
}
