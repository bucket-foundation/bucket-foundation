import BucketKit
import SwiftUI
import UserNotifications

@main
struct PolingualApp: App {
    @State private var account: Account
    @State private var store: LangStore
    @State private var gate: Gate
    @State private var subs: Subscriptions
    @State private var reminders = Reminders()
    @State private var groups: GroupStore
    @State private var lobbies: LobbyStore
    @Environment(\.scenePhase) private var phase
    #if os(iOS)
    @UIApplicationDelegateAdaptor(PushAppDelegate.self) private var pushDelegate
    #endif

    init() {
        InterfaceLanguage.restore()
        EnjoyAsk.noteFirstOpen()
        UNUserNotificationCenter.current().delegate = NotificationPresenter.shared
        #if DEBUG
        let api = BucketAPI(base: BucketAPI.debugBase(arguments: ProcessInfo.processInfo.arguments, environment: ProcessInfo.processInfo.environment) ?? BucketAPI.production)
        #else
        let api = BucketAPI()
        #endif
        #if DEBUG
        let fresh = Launch.flag("-freshGuest")
        if Launch.flag("-replayOnboarding") { PlanPaywall.replay() }
        let sessions: SessionStore = fresh ? MemorySessionStore() : KeychainSessionStore(accessGroup: "QQ6D6A2LLS.foundation.bucket.shared")
        let disk = fresh ? FileLangDisk(root: FileManager.default.temporaryDirectory.appending(path: "langs-\(UUID().uuidString)", directoryHint: .isDirectory)) : FileLangDisk()
        #else
        let sessions: SessionStore = KeychainSessionStore(accessGroup: "QQ6D6A2LLS.foundation.bucket.shared")
        let disk = FileLangDisk()
        #endif
        let account = Account(api: api, store: sessions, lock: FileRefreshLock(appGroup: WidgetSnapshot.group))
        let store = LangStore(api: api, disk: disk, user: { account.session?.userId }, token: { await account.freshToken() })
        store.pullWait = .seconds(4)
        PushRegistry.shared.api = api
        PushRegistry.shared.token = { await account.freshToken() }
        PushRegistry.shared.user = { account.session?.userId }
        LangVoice.shared.store = store
        NetworkWatch.shared.onReconnect { await store.resync() }
        NetworkWatch.shared.start()
        _account = State(initialValue: account)
        Beta.shared.account = account
        _store = State(initialValue: store)
        _gate = State(initialValue: Gate(account: account))
        let groups = GroupStore(api: api, token: { await account.freshToken() })
        groups.donor = IntentShareDonor(appGroup: WidgetSnapshot.group)
        _groups = State(initialValue: groups)
        _lobbies = State(initialValue: LobbyStore(api: api, token: { await account.freshToken() }, guest: GuestPass(api: api) { UserDefaults.standard.string(forKey: "groups.displayName") ?? "" }))
        let web = WebMembership(vault: KeychainWebEntitlementVault(), userId: account.session?.userId) { token, user in await api.webEntitlement(token: token, userId: user) }
        _subs = State(initialValue: Subscriptions(forced: Subscriptions.launchOverride(), web: web))
    }

    var body: some Scene {
        WindowGroup {
            PolingualRoot()
                #if os(macOS)
                .frame(minWidth: 960, minHeight: 680)
                #endif
                .environment(account)
                .environment(store)
                .environment(gate)
                .environment(subs)
                .environment(reminders)
                .environment(groups)
                .environment(lobbies)
                .interfaceLanguage(store)
                .preferredColorScheme(.light)
                .task { Connectivity.shared.watch("lang-store") { online in Task { await store.connectivityChanged(online: online) } } }
                .onChange(of: phase) { _, p in
                    guard p == .background || p == .active else { return }
                    if p == .active { Beta.shared.foreground(account) } else { Beta.shared.background(account) }
                    backgroundSafe {
                        if p == .active {
                            await store.retryPending()
                            await subs.web.refresh(userId: account.session?.userId) { await account.freshToken() }
                            await NetworkWatch.shared.resync().value
                            await reminders.sync()
                            await PushRegistry.shared.refresh()
                            #if DEBUG
                            if !DemoGroup.on { await groups.load() }
                            #else
                            await groups.load()
                            #endif
                        }
                        if p == .background { await CheerNotifier.post(groups) }
                        await reminders.reschedule(title: "Polingual") { langForecast(store, at: $0) }
                        WidgetSync.refresh(store)
                        #if os(iOS)
                        WatchBridge.shared.store = store
                        WatchBridge.shared.sink = store
                        WatchBridge.shared.send()
                        #endif
                        await WordOfDayReminder.schedule(store, enabled: reminders.wordOfDay)
                    }
                }
                .task(id: account.session?.userId) {
                    await subs.web.refresh(userId: account.session?.userId) { await account.freshToken() }
                }
                .onChange(of: subs.access) {
                    #if os(iOS)
                    WatchBridge.shared.send()
                    #endif
                }
                .onChange(of: reminders.wordOfDay) {
                    backgroundSafe {
                        await WordOfDayReminder.schedule(store, enabled: reminders.wordOfDay)
                        await PushRegistry.shared.refresh()
                    }
                }
                .onChange(of: reminders.enabled) {
                    backgroundSafe {
                        await reminders.reschedule(title: "Polingual") { langForecast(store, at: $0) }
                        await PushRegistry.shared.refresh()
                    }
                }
                .task {
                    await reminders.sync()
                    await PushRegistry.shared.retryPending()
                    #if os(iOS)
                    WatchBridge.shared.allowed = { subs.access.open }
                    WatchBridge.shared.start(store)
                    #endif
                }
                .tint(PL.tyrian)
        }
        #if os(macOS)
        .defaultSize(width: 1180, height: 820)
        #endif
    }
}

enum PolingualLaunch {
    static func value(_ flag: String) -> String? {
        #if DEBUG
        let args = ProcessInfo.processInfo.arguments
        guard let i = args.firstIndex(of: flag), i + 1 < args.count else { return nil }
        return args[i + 1]
        #else
        return nil
        #endif
    }
}
