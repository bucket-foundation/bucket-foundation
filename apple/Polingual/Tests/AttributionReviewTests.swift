import Foundation
import Testing
@testable import Polingual

@Test func heardAboutSendsOnceWithDetail() throws {
    let d = UserDefaults(suiteName: "heard-\(UUID().uuidString)")!
    let data = try #require(AppFunnel.body("heard_about", detail: "tiktok", defaults: d, makeId: { "v1" }))
    let json = try #require(JSONSerialization.jsonObject(with: data) as? [String: Any])
    #expect(json["visitor"] as? String == "v1")
    let event = try #require((json["events"] as? [[String: String]])?.first)
    #expect(event["name"] == "heard_about")
    #expect(event["detail"] == "tiktok")
    #expect(AppFunnel.body("heard_about", detail: "reddit", defaults: d) != nil)
    d.set("1", forKey: AppFunnel.oncePrefix + "heard_about")
    #expect(AppFunnel.body("heard_about", detail: "reddit", defaults: d) == nil)
}

@Test func enjoyAskWaitsForDayThreeOrAWeekStreak() {
    let day = EnjoyAsk.day
    let start = 1_000_000.0
    #expect(!EnjoyAsk.due(streak: 1, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + day))
    #expect(EnjoyAsk.due(streak: 1, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + 2 * day))
    #expect(EnjoyAsk.due(streak: 7, graded: 5, correct: 5, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 7, graded: 10, correct: 6, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 7, graded: 0, correct: 0, firstOpen: start, last: 0, now: start + day))
    #expect(!EnjoyAsk.due(streak: 9, graded: 5, correct: 5, firstOpen: start, last: start + 3 * day, now: start + 100 * day))
    #expect(EnjoyAsk.due(streak: 9, graded: 5, correct: 5, firstOpen: start, last: start + 3 * day, now: start + 123 * day))
}
