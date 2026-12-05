import Foundation
import Testing
@testable import BucketKit

@Suite struct BandStudyTests {
    let now = 1_792_508_400_000.0

    func corpus() throws -> LangCorpus {
        buildLangCorpus(core: try langFixture("core"), cognates: try langFixture("cognates"), phrases: try langFixture("phrases"), layers: try langFixture("layers"))
    }

    func words(_ corpus: LangCorpus, _ sys: LangSystem, _ lang: String) -> [LangItem] {
        corpus.items.filter { $0.kind == .word && usable($0, sys.root, lang) }
    }

    func ranked(_ items: [LangItem], _ lang: String) -> FrequencyRank {
        FrequencyRank([lang: items.enumerated().map { TopWord(rank: $0.offset + 1, word: $0.element.form(lang)!, meaning: "", band: "A1") }])
    }

    @Test func newWordsComeFromTheBandInRankOrder() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(30))
        let freq = ranked(list, "fr")
        let q = BandStudy.queue(sys, lang: "fr", band: 20, corpus, EngineState(), now: now, freq: freq)
        let intros = q.filter { $0.stage == .intro }.map(\.itemId)
        #expect(intros.count == BandStudy.newPerRound)
        #expect(intros.allSatisfy { id in list.prefix(20).contains { $0.id == id } })
        #expect(Set(q.filter { $0.stage == .check }.map(\.itemId)) == Set(intros))
        #expect(q.allSatisfy { $0.lang == "fr" })
    }

    @Test func wordsOutsideTheBandStayOut() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(30))
        let freq = ranked(list, "fr")
        let q = BandStudy.queue(sys, lang: "fr", band: 3, corpus, EngineState(), now: now, freq: freq)
        #expect(Set(q.map(\.itemId)) == Set(list.prefix(3).map(\.id)))
        let unranked = BandStudy.queue(sys, lang: "fr", band: 5000, corpus, EngineState(), now: now, freq: FrequencyRank([:]))
        #expect(unranked.isEmpty)
    }

    @Test func dueCardsInTheBandComeBackAsReviews() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(30))
        let freq = ranked(list, "fr")
        var st = EngineState()
        for (i, item) in list.prefix(4).enumerated() {
            var c = Card(state: "review")
            c.reps = 2
            c.stability = 3
            c.due = now - Double(4 - i) * 60_000
            st.cards[cardId("fr", item.id)] = c
        }
        var outside = Card(state: "review")
        outside.due = now - 1
        st.cards[cardId("fr", list[25].id)] = outside
        let q = BandStudy.queue(sys, lang: "fr", band: 10, corpus, st, now: now, freq: freq)
        let reviews = q.filter { $0.stage == .review }.map(\.itemId)
        #expect(reviews == list.prefix(4).map(\.id))
        #expect(!q.contains { $0.itemId == list[25].id })
        #expect(q.filter { $0.stage == .intro }.count == BandStudy.newPerRound)
        #expect(BandStudy.progress(sys, lang: "fr", band: 10, corpus, st, freq: freq) == BandProgress(started: 4, total: 10))
    }

    @Test func finishedBandPracticesTheWeakestCards() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(5))
        let freq = ranked(list, "fr")
        var st = EngineState()
        for item in list { st = gradeCard(st, "fr", item.id, 3, now: now - 1_000, tz: "UTC") }
        let q = BandStudy.queue(sys, lang: "fr", band: 5, corpus, st, now: now, freq: freq)
        #expect(Set(q.map(\.itemId)) == Set(list.map(\.id)))
        #expect(q.allSatisfy { $0.stage == .review })
    }

    @Test func otherTargetLanguagesStayOutOfTheRound() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr", "es"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(30))
        let q = BandStudy.queue(sys, lang: "fr", band: 30, corpus, EngineState(), now: now, freq: ranked(list, "fr"))
        #expect(!q.isEmpty)
        #expect(q.allSatisfy { $0.lang == "fr" })
        #expect(BandStudy.queue(sys, lang: "de", band: 30, corpus, EngineState(), now: now, freq: ranked(list, "fr")).isEmpty)
    }

    @Test func heldOutWordsLeaveTheRoundAndTheCount() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr"], [], now: now)
        let list = Array(words(corpus, sys, "fr").prefix(10))
        let freq = ranked(list, "fr")
        let held = ["fr": Set([YesNoTest.normalizeWord(list[0].form("fr")!)])]
        let q = BandStudy.queue(sys, lang: "fr", band: 10, corpus, EngineState(), now: now, freq: freq, heldOut: held)
        #expect(!q.contains { $0.itemId == list[0].id })
        #expect(BandStudy.progress(sys, lang: "fr", band: 10, corpus, EngineState(), freq: freq, heldOut: held).total == 9)
    }

    @Test func progressCountsOnlyTheChosenLanguageInAMixedSet() throws {
        let corpus = try corpus()
        let sys = try createSystem("en", ["fr", "es"], [], now: now)
        let list = Array(words(corpus, sys, "fr").filter { usable($0, sys.root, "es") }.prefix(6))
        let freq = ranked(list, "fr")
        var st = EngineState()
        for item in list.prefix(2) { st = gradeCard(st, "fr", item.id, 3, now: now - 1_000, tz: "UTC") }
        let es = try #require(list.last)
        st = gradeCard(st, "es", es.id, 3, now: now - 1_000, tz: "UTC")
        #expect(st.cards.started(cardId("es", es.id)))
        #expect(BandStudy.progress(sys, lang: "fr", band: 6, corpus, st, freq: freq) == BandProgress(started: 2, total: 6))
    }
}
