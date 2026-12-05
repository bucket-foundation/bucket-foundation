import Foundation

public enum Season: String, Sendable, Equatable {
    case holidays
    case plain

    public enum Greeting: String, Sendable, Equatable {
        case holidays
        case newYear
    }

    public static func at(_ date: Date, calendar: Calendar = .current) -> Season {
        let c = calendar.dateComponents([.month, .day], from: date)
        guard let month = c.month, let day = c.day else { return .plain }
        return month == 12 || (month == 1 && day <= 6) ? .holidays : .plain
    }

    public static func greeting(_ date: Date, calendar: Calendar = .current) -> Greeting? {
        guard at(date, calendar: calendar) == .holidays else { return nil }
        let c = calendar.dateComponents([.month, .day], from: date)
        return c.month == 1 || c.day == 31 ? .newYear : .holidays
    }

    public static func date(argument: String?, calendar: Calendar = .current) -> Date? {
        guard let argument else { return nil }
        let parts = argument.split(separator: "-").compactMap { Int($0) }
        guard parts.count == 3 else { return nil }
        var c = DateComponents()
        c.year = parts[0]
        c.month = parts[1]
        c.day = parts[2]
        c.hour = 12
        guard let date = calendar.date(from: c), calendar.component(.month, from: date) == parts[1] else { return nil }
        return date
    }

    public var festive: Bool { self == .holidays }
}
