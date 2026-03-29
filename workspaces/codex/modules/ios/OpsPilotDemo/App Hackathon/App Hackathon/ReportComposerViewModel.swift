import Foundation
import Combine

@MainActor
final class ReportComposerViewModel: ObservableObject {
    @Published var draft = FieldReportDraft()
    @Published var selectedAction: TechnicianAction?
    @Published var showConfirmation = false
    @Published var isAuthenticated = false

    let quickParts = [
        "Blue scrub pad",
        "Neutral detergent",
        "Rear squeegee kit",
        "Warning sticker roll"
    ]

    let availableRobot = RobotSnapshot(
        id: "robot-001",
        model: "FML-S300",
        typeNumber: "S300-LB-02",
        location: "Cologne HQ / Lobby 02",
        status: "Aktiv",
        batteryLevel: 82,
        lastService: "28.03.2026 17:30"
    )

    private let technicianProfiles = [
        TechnicianProfile(pin: "4821", name: "Ralf Mertens", companyName: "Sparkle Facilities GmbH"),
        TechnicianProfile(pin: "1104", name: "Julia Schneider", companyName: "RetailShine Nord"),
        TechnicianProfile(pin: "7735", name: "Thomas Becker", companyName: "MediClean Services"),
    ]

    var confirmationText: String {
        draft.lastSentMessage.isEmpty ? "Meldung gesendet." : draft.lastSentMessage
    }

    var canUnlock: Bool {
        draft.technicianPin.count == 4
    }

    func unlockFromQr() {
        guard let technician = technicianProfiles.first(where: { $0.pin == draft.technicianPin }) else {
            draft.lastSentMessage = "PIN nicht erkannt. Bitte 4-stellige Techniker-ID pruefen."
            showConfirmation = true
            return
        }

        draft.technicianName = technician.name
        draft.companyName = technician.companyName
        draft.siteName = availableRobot.location
        draft.robotLabel = "\(availableRobot.model) / \(availableRobot.typeNumber)"
        draft.channel = .qr
        selectedAction = nil
        showConfirmation = false
        isAuthenticated = true
    }

    func choose(_ action: TechnicianAction) {
        selectedAction = action
        showConfirmation = false
        draft.message = ""
    }

    func send() {
        let summary: String
        switch selectedAction {
        case .problemReport:
            summary = "Problem fuer \(draft.robotLabel) an Operations gemeldet."
        case .statusCheck:
            summary = "Status Check fuer \(draft.robotLabel) aktualisiert."
        case .directCall:
            summary = "Direktanruf fuer \(draft.companyName) vorbereitet."
        case .companyMessage:
            summary = "Nachricht an \(draft.companyName) wurde vorgemerkt."
        case .reorder:
            summary = "Nachbestellung mit Menge \(draft.quantity) wurde erfasst."
        case .liveVision:
            summary = "Live Vision Analyse fuer \(draft.robotLabel) gestartet."
        case .none:
            summary = "Aktion gespeichert."
        }

        draft.lastSentMessage = summary
        showConfirmation = true
    }
}
