import BucketKit
import SwiftUI

extension CheerReaction {
    var label: String {
        switch self {
        case .highFive: String(localized: "High five")
        case .niceStreak: String(localized: "Nice streak")
        case .raceYou: String(localized: "Race you")
        case .keepGoing: String(localized: "Keep going")
        }
    }

    var symbol: String {
        switch self {
        case .highFive: "hand.wave.fill"
        case .niceStreak: "flame.fill"
        case .raceYou: "figure.run"
        case .keepGoing: "bolt.fill"
        }
    }

    var face: Color {
        switch self {
        case .highFive: PL.malachite
        case .niceStreak: PL.vermilion
        case .raceYou: PL.lapis
        case .keepGoing: PL.tyrian
        }
    }
}

extension Cheer {
    var line: String {
        switch reaction {
        case .highFive: String(localized: "\(fromName) sent you a high five.")
        case .niceStreak: String(localized: "\(fromName) says nice streak.")
        case .raceYou: String(localized: "\(fromName) wants to race you this week.")
        case .keepGoing: String(localized: "\(fromName) says keep going.")
        case nil: kind == .cheer ? String(localized: "\(fromName) cheered you on.") : String(localized: "\(fromName) nudged you to study today.")
        }
    }

    var symbol: String { reaction?.symbol ?? (kind == .cheer ? "hands.clap.fill" : "bell.fill") }
}

struct StandingTile: View {
    let standing: GroupStanding

    var member: GroupMember { standing.member }
    var ink: Color { member.isMe ? PL.paper : PL.ink }
    var soft: Color { member.isMe ? PL.paper.opacity(0.85) : PL.inkDim }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 8) {
                Avatar(member: member, size: 40)
                Spacer(minLength: 0)
                Text("#\(standing.rank)").font(PL.wordFont(22)).foregroundStyle(ink)
            }
            Text(member.isMe ? String(localized: "You") : member.name)
                .font(PL.wordFont(18))
                .foregroundStyle(ink)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
            VStack(alignment: .leading, spacing: 3) {
                stat("checkmark.circle.fill", String(localized: "\(member.weekReviews) this week"))
                stat("flame.fill", dayStreak(member.streak))
                stat("star.fill", String(localized: "\(member.wordsMastered) mastered"))
            }
            HStack(spacing: 3) {
                ForEach(member.languages.prefix(4)) { FlagTile(lang: $0.lang, size: 22) }
                if member.languages.count > 4 {
                    Text(verbatim: "+\(member.languages.count - 4)").font(PL.text(11, .bold)).foregroundStyle(soft)
                }
            }
            .frame(height: 24)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .modifier(GameLip(face: member.isMe ? PL.lapis : PL.card, lip: member.isMe ? PL.lapisDeep : PL.paper3))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Text(summary))
    }

    func stat(_ symbol: String, _ text: String) -> some View {
        HStack(spacing: 5) {
            Image(systemName: symbol).frame(width: 14)
            Text(text).lineLimit(1).minimumScaleFactor(0.7)
        }
        .font(PL.text(12, .semibold))
        .foregroundStyle(soft)
    }

    var summary: String {
        member.isMe
            ? String(localized: "You, rank \(standing.rank), \(member.weekReviews) cards this week, \(member.streak) day streak, \(member.wordsMastered) words mastered")
            : String(localized: "\(member.name), rank \(standing.rank), \(member.weekReviews) cards this week, \(member.streak) day streak, \(member.wordsMastered) words mastered")
    }
}

struct StandingsSection: View {
    let group: LearningGroup
    @Binding var opening: String?
    @Binding var removing: GroupMember?
    @Binding var reporting: ModerationTarget?
    @Binding var blocking: ModerationTarget?

    var body: some View {
        Section {
            LazyVGrid(columns: learnColumns, spacing: 14) {
                ForEach(group.standings) { s in
                    Button { opening = s.member.userId } label: { StandingTile(standing: s) }
                        .buttonStyle(.plain)
                        .contextMenu { actions(s.member) }
                }
            }
            .listRowBackground(Color.clear)
            .listRowInsets(EdgeInsets(top: 4, leading: 0, bottom: 4, trailing: 0))
            .listRowSeparator(.hidden)
            if group.members.count > 1 {
                ShareObjectButton(.standings(group.shareStandings()), wide: true)
                    .listRowBackground(Color.clear)
                    .listRowInsets(EdgeInsets(top: 4, leading: 0, bottom: 4, trailing: 0))
                    .listRowSeparator(.hidden)
            }
        } header: {
            Eyebrow(text: "This week")
        }
    }

    @ViewBuilder func actions(_ m: GroupMember) -> some View {
        if group.isOwner && !m.isMe {
            Button("Remove", systemImage: "person.badge.minus", role: .destructive) { removing = m }
        }
        if !m.isMe {
            Button("Report", systemImage: "flag") { reporting = ModerationTarget(member: m, groupId: group.id) }
            Button("Block", systemImage: "hand.raised", role: .destructive) { blocking = ModerationTarget(member: m, groupId: group.id) }
        }
    }
}

struct ReactionSection: View {
    let group: LearningGroup
    @State private var picked: String?

    var others: [GroupMember] { group.standings.map(\.member).filter { !$0.isMe } }

    var body: some View {
        if let target = others.first(where: { $0.userId == picked }) ?? others.first {
            Section {
                if others.count > 1 {
                    Picker("Send to", selection: Binding(get: { target.userId }, set: { picked = $0 })) {
                        ForEach(others) { Text($0.name).tag($0.userId) }
                    }
                    .pickerStyle(.menu)
                }
                ReactionRow(member: target, groupId: group.id).id(target.userId)
            } header: {
                Eyebrow(text: "Send a reaction")
            } footer: {
                Text("Reactions are presets. Blocking someone stops them.")
            }
        }
    }
}

struct ReactionRow: View {
    let member: GroupMember
    let groupId: String
    @Environment(GroupStore.self) private var groups
    @State private var sent: CheerReaction?
    @State private var nudged = false
    @State private var nudging = false
    @State private var note: String?

    var reactions: [CheerReaction] { CheerReaction.shown(streak: member.streak) }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if !member.studiedToday {
                Button { Task { await nudge() } } label: {
                    Label(nudged ? String(localized: "Nudged") : String(localized: "Nudge"), systemImage: nudged ? "checkmark" : "bell.fill")
                        .font(PL.text(17, .bold))
                        .foregroundStyle(PL.paper)
                        .frame(maxWidth: .infinity, minHeight: 44)
                        .modifier(GameLip(face: PL.tyrian, lip: PL.tyrian.mix(with: .black, by: 0.3), radius: 12))
                }
                .buttonStyle(.plain)
                .disabled(nudged || nudging || groups.busy)
                .accessibilityLabel(Text("Nudge \(member.name)"))
                .accessibilityIdentifier("member-nudge")
            }
            HStack(alignment: .top, spacing: 8) {
                ForEach(reactions, id: \.self) { r in
                    Button { Task { await send(r) } } label: { face(r) }
                        .buttonStyle(.plain)
                        .disabled(sent != nil || groups.busy)
                        .accessibilityLabel(Text("\(r.label) to \(member.name)"))
                        .accessibilityIdentifier("reaction-\(r.rawValue)")
                }
            }
            if let note { Text(note).font(PL.text(13)).foregroundStyle(PL.inkDim) }
        }
        .padding(.vertical, 4)
    }

    func face(_ r: CheerReaction) -> some View {
        VStack(spacing: 4) {
            Image(systemName: sent == r ? "checkmark" : r.symbol).font(PL.script(20, .bold))
            Text(r.label)
                .font(PL.text(11, .bold))
                .multilineTextAlignment(.center)
                .lineLimit(2, reservesSpace: true)
                .minimumScaleFactor(0.8)
        }
        .foregroundStyle(PL.paper)
        .padding(.vertical, 8)
        .padding(.horizontal, 4)
        .frame(maxWidth: .infinity)
        .modifier(GameLip(face: r.face, lip: r.face.mix(with: .black, by: 0.3), radius: 12))
        .opacity(sent == nil || sent == r ? 1 : 0.5)
    }

    func nudge() async {
        #if DEBUG
        if DemoGroup.on {
            nudged = true
            return
        }
        #endif
        guard !nudging else { return }
        nudging = true
        defer { nudging = false }
        do {
            try await groups.cheer(member, in: groupId)
            nudged = true
            haptic(true)
            note = nil
        } catch let e where e == .cheerLimit || e == .nudgeNotNeeded {
            note = groupMessage(e)
            await groups.load()
        } catch {
            note = error == .groupNotFound ? String(localized: "They are no longer in this group.") : groupMessage(error)
            if error == .groupNotFound { await groups.load() }
        }
    }

    func send(_ r: CheerReaction) async {
        #if DEBUG
        if DemoGroup.on {
            sent = r
            return
        }
        #endif
        do {
            try await groups.react(r, to: member, in: groupId)
            sent = r
            haptic(true)
            note = nil
        } catch {
            note = error == .groupNotFound ? String(localized: "They are no longer in this group.") : groupMessage(error)
            if error == .groupNotFound { await groups.load() }
        }
    }
}
