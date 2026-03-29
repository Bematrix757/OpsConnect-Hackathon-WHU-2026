import Foundation

enum IntakeChannel: String, CaseIterable, Identifiable {
    case qr = "QR"
    case whatsapp = "WhatsApp"
    case app = "App"

    var id: String { rawValue }
}

enum TechnicianAction: String, CaseIterable, Identifiable {
    case problemReport = "Problem melden"
    case statusCheck = "Status Check"
    case directCall = "Direkt anrufen"
    case companyMessage = "Nachricht an Firma"
    case reorder = "Nachbestellung"
    case liveVision = "Live Vision Assist"

    var id: String { rawValue }
}

struct RobotSnapshot {
    let id: String
    let model: String
    let typeNumber: String
    let location: String
    let status: String
    let batteryLevel: Int
    let lastService: String
}

struct TechnicianProfile {
    let pin: String
    let name: String
    let companyName: String
}

struct FieldReportDraft {
    var technicianPin = ""
    var technicianName = ""
    var companyName = ""
    var siteName = ""
    var robotLabel = ""
    var message = ""
    var quantity = 1
    var channel: IntakeChannel = .qr
    var lastSentMessage = ""
}
