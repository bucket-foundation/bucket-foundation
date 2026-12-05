import BucketKit
import SwiftUI

enum SeasonClock {
    static var now: Date {
        #if DEBUG
        if let date = Season.date(argument: Launch.value("-seasonDate")) { return date }
        #endif
        return Date()
    }

    static var season: Season { Season.at(now) }
    static var festive: Bool { season.festive }

    static var greetingKind: Season.Greeting? { Season.greeting(now) }

    static var greeting: String? {
        switch greetingKind {
        case .holidays: String(localized: "Happy holidays")
        case .newYear: String(localized: "Happy New Year")
        case nil: nil
        }
    }
}

enum HolidayPalette {
    static let red = PL.vermilion
    static let green = PL.malachite
    static let gold = PL.ochre
    static let night = PL.tyrian
    static let bulbs: [Color] = [red, gold, green, PL.paper, red, green, gold]
}

extension TodayLooks {
    static let holiday = TileLook.vivid(HolidayPalette.green, PL.malachiteDeep)
}

struct HolidayLights: View {
    var count = 14
    var frozen = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var still: Bool { reduceMotion || frozen }

    var body: some View {
        TimelineView(.periodic(from: .now, by: still ? 3600 : 1.2)) { context in
            let tick = still ? 0 : Int(context.date.timeIntervalSinceReferenceDate / 1.2)
            GeometryReader { g in
                let step = g.size.width / CGFloat(count)
                ZStack(alignment: .topLeading) {
                    Path { p in
                        p.move(to: CGPoint(x: 0, y: 4))
                        for i in 0..<count {
                            let x = step * CGFloat(i)
                            p.addQuadCurve(to: CGPoint(x: x + step, y: 4), control: CGPoint(x: x + step / 2, y: 14))
                        }
                    }
                    .stroke(PL.ink.opacity(0.35), lineWidth: 1.2)
                    ForEach(0..<count, id: \.self) { i in
                        let lit = still || (i + tick) % 3 != 0
                        Capsule()
                            .fill(HolidayPalette.bulbs[i % HolidayPalette.bulbs.count])
                            .frame(width: 7, height: 11)
                            .opacity(lit ? 1 : 0.45)
                            .shadow(color: HolidayPalette.bulbs[i % HolidayPalette.bulbs.count].opacity(lit ? 0.7 : 0), radius: 4)
                            .position(x: step * CGFloat(i) + step / 2, y: 15)
                            .animation(still ? nil : .easeInOut(duration: 0.6), value: lit)
                    }
                }
            }
        }
        .frame(height: 24)
        .accessibilityHidden(true)
    }
}

struct HolidaySnow: View {
    var flakes = 26
    var color = PL.paper
    var frozen = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    var still: Bool { reduceMotion || frozen }

    var body: some View {
        TimelineView(.animation(minimumInterval: 1 / 20, paused: still)) { context in
            Canvas { ctx, size in
                let t = still ? 0 : context.date.timeIntervalSinceReferenceDate
                for i in 0..<flakes {
                    let seed = Double(i) * 12.9898
                    let x0 = (sin(seed) * 43758.5453).truncatingRemainder(dividingBy: 1).magnitude
                    let speed = 8 + (cos(seed) * 9.0).magnitude
                    let r = 1.4 + (sin(seed * 3) * 1.6).magnitude
                    let y = (Double(i) * 37 + t * speed).truncatingRemainder(dividingBy: size.height + 10) - 5
                    let x = x0 * size.width + sin(t / 2 + Double(i)) * 6
                    ctx.fill(Path(ellipseIn: CGRect(x: x, y: y, width: r * 2, height: r * 2)), with: .color(color.opacity(0.55 + r / 10)))
                }
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }
}

struct HolidayDecor: ViewModifier {
    let on: Bool
    var snow = PL.lapisSoft

    func body(content: Content) -> some View {
        if on {
            content
                .background(alignment: .top) { HolidaySnow(color: snow).frame(height: 140).mask(LinearGradient(colors: [.black, .clear], startPoint: .top, endPoint: .bottom)) }
                .overlay(alignment: .top) { HolidayLights().padding(.horizontal, -8).offset(y: -10) }
        } else {
            content
        }
    }
}

extension View {
    func holidayDecor(_ on: Bool, snow: Color = PL.lapisSoft) -> some View { modifier(HolidayDecor(on: on, snow: snow)) }
}

extension LangStore {
    func holidayLangs(among list: [String]? = nil) -> [String] {
        guard let corpus else { return [] }
        let langs = list ?? gameLangs
        return langs.filter { l in systems.contains { $0.targets.contains(l) && !HolidayWords.items(corpus, root: $0.root, lang: l).isEmpty } }
    }

    func holidaySystem(_ lang: String) -> LangSystem? {
        systems.first { $0.targets.contains(lang) }
    }

    func holidayGreetings(_ langs: [String]) -> [(lang: String, text: String)] {
        let kind = SeasonClock.greetingKind ?? .holidays
        return langs.compactMap { l in HolidayWords.greeting(corpus, lang: l, kind: kind).map { (l, $0.prefix(1).uppercased() + $0.dropFirst()) } }
    }

    var wordsLearned: Int {
        guard let corpus else { return 0 }
        let now = Date().timeIntervalSince1970 * 1000
        return systems.reduce(0) { $0 + systemSummary($1, corpus, state($1.id), now: now).started }
    }
}

extension StudyBand {
    static func holiday(_ lang: String) -> StudyBand { StudyBand(lang: lang, rank: 0, holiday: true) }
}

struct HolidayTodayCard: View {
    @Environment(LangStore.self) private var langs
    let share: () -> Void

    var body: some View {
        let shown = langs.holidayLangs()
        let lines = langs.holidayGreetings(Array(shown.prefix(4)))
        let plan = TodayPlanStore.shared
        let missing = shown.map { TodayItem.activity(.holiday($0)) }.filter { !plan.contains($0.id) }
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 10) {
                Image(systemName: "snowflake").font(PL.text(22, .bold)).foregroundStyle(PL.paper)
                Text(SeasonClock.greeting ?? "").font(PL.script(22, .heavy)).foregroundStyle(PL.paper)
            }
            ForEach(lines, id: \.lang) { line in
                HStack(spacing: 10) {
                    FlagTile(lang: line.lang, size: 22)
                    Text(line.text).font(PL.script(17, .bold)).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.7)
                }
                .accessibilityElement(children: .combine)
            }
            HStack(spacing: 10) {
                if !missing.isEmpty {
                    Button {
                        for item in missing { plan.add(item) }
                    } label: {
                        Label("Add holiday words", systemImage: "plus.circle.fill").font(PL.text(14, .bold)).lineLimit(1).minimumScaleFactor(0.7)
                    }
                    .buttonStyle(PLOption(align: .center))
                    .accessibilityIdentifier("today.holiday.add")
                }
                if Feedback.isPolingual {
                    Button(action: share) {
                        Label("Share a holiday card", systemImage: "gift.fill").font(PL.text(14, .bold)).lineLimit(1).minimumScaleFactor(0.7)
                    }
                    .buttonStyle(D8Primary())
                    .accessibilityIdentifier("today.holiday.share")
                }
            }
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background {
            ZStack {
                RoundedRectangle(cornerRadius: PL.Radius.xl).fill(LinearGradient(colors: [HolidayPalette.night, PL.tyrianDeep], startPoint: .topLeading, endPoint: .bottomTrailing))
                HolidaySnow(flakes: 18).clipShape(.rect(cornerRadius: PL.Radius.xl))
            }
        }
        .overlay(alignment: .top) { HolidayLights(count: 10).padding(.horizontal, 12).offset(y: -6) }
        .environment(\.colorScheme, .light)
        .accessibilityIdentifier("today.holiday")
    }
}

struct HolidayCard: View {
    let greetings: [(lang: String, text: String)]
    let streak: Int
    let learned: Int

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                ShareBrand(mark: 44, color: PL.paper)
                Spacer()
                Image(systemName: "gift.fill").font(PL.text(40)).foregroundStyle(HolidayPalette.gold)
            }
            Spacer(minLength: 0)
            ForEach(greetings.prefix(5), id: \.lang) { g in
                HStack(spacing: 14) {
                    FlagTile(lang: g.lang, size: 46)
                    Text(g.text).font(PL.script(38, .heavy)).foregroundStyle(PL.paper).lineLimit(1).minimumScaleFactor(0.4)
                }
            }
            Spacer(minLength: 0)
            HStack(alignment: .firstTextBaseline, spacing: 10) {
                if streak > 0 {
                    Image(systemName: "flame.fill").font(PL.text(30)).foregroundStyle(HolidayPalette.gold)
                    Text("\(streak) day streak").font(PL.script(28, .heavy)).foregroundStyle(PL.paper)
                } else if learned > 0 {
                    Image(systemName: "star.fill").font(PL.text(30)).foregroundStyle(HolidayPalette.gold)
                    Text("\(learned) words learned").font(PL.script(28, .heavy)).foregroundStyle(PL.paper)
                }
            }
            Text("Learning languages with \(Feedback.appName)").font(PL.capsFont(16)).tracking(1.2).foregroundStyle(HolidayPalette.gold)
        }
        .padding(.horizontal, 44)
        .padding(.top, 64)
        .padding(.bottom, 52)
        .frame(width: ShareCardView.size.width, height: ShareCardView.size.height, alignment: .leading)
        .background {
            ZStack {
                LinearGradient(colors: [HolidayPalette.night, PL.tyrianDeep], startPoint: .top, endPoint: .bottom)
                HolidaySnow(flakes: 40, frozen: true)
            }
        }
        .overlay(alignment: .top) { HolidayLights(count: 12, frozen: true).padding(.horizontal, 10).padding(.top, 6) }
        .overlay(alignment: .bottom) {
            HStack(spacing: 0) {
                HolidayPalette.red
                HolidayPalette.green
                HolidayPalette.gold
                HolidayPalette.green
                HolidayPalette.red
            }
            .frame(height: 14)
        }
        .environment(\.colorScheme, .light)
    }
}

struct HolidayShareSheet: View {
    @Environment(LangStore.self) private var langs
    @Environment(\.dismiss) private var dismiss

    var card: HolidayCard {
        let shown = langs.holidayLangs()
        let greetings = langs.holidayGreetings(shown.isEmpty ? ["en"] : shown)
        return HolidayCard(greetings: greetings, streak: langStreak(langs), learned: langs.wordsLearned)
    }

    @State private var image: Image?

    func render() -> Image? {
        let r = ImageRenderer(content: card)
        r.scale = 2
        return r.cgImage.map { Image(decorative: $0, scale: 2) }
    }

    var body: some View {
        NavigationStack {
            GeometryReader { g in
                let width = min(g.size.width - 48, (g.size.height - 120) * 0.8, 420)
                VStack(spacing: 20) {
                    card
                        .scaleEffect(width / ShareCardView.size.width, anchor: .topLeading)
                        .frame(width: width, height: width * 1.25, alignment: .topLeading)
                        .clipShape(.rect(cornerRadius: PL.Radius.lg))
                        .accessibilityElement()
                        .accessibilityLabel(Text("Share a holiday card"))
                    if let image {
                        let message = String(localized: "I'm learning languages together on \(Feedback.appName). Join me:")
                        ShareLink(item: Share.appLink, subject: Text(SeasonClock.greeting ?? ""), message: Text(message), preview: SharePreview(message, image: image)) {
                            Label("Share", systemImage: "square.and.arrow.up").frame(maxWidth: .infinity)
                        }
                        .buttonStyle(D8Primary())
                        .padding(.horizontal, 24)
                        .accessibilityIdentifier("holiday.share.send")
                    }
                }
                .frame(maxWidth: .infinity)
                .padding(.top, 16)
            }
            .paper()
            .task { if image == nil { image = render() } }
            .navigationTitle("Share a holiday card")
            .inlineTitle()
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } } }
        }
        .presentationDetents([.large])
    }
}

enum HolidayOffer {
    static let key = "holiday.share.offeredDay"

    static func due(today: String, defaults: UserDefaults = .standard) -> Bool {
        guard Feedback.isPolingual, SeasonClock.festive, defaults.string(forKey: key) != today else { return false }
        defaults.set(today, forKey: key)
        return true
    }
}
