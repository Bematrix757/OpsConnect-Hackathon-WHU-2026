import PhotosUI
import SwiftUI

// MARK: - Models
enum ReportMode: String, CaseIterable, Identifiable {
    case problem = "Problem melden"
    case reorder = "Nachbestellen"
    case photo = "Foto senden"
    var id: String { rawValue }
}

enum IntakeChannel: String, CaseIterable, Identifiable {
    case qr = "QR-Code"
    case whatsapp = "WhatsApp"
    case app = "App"
    var id: String { rawValue }
}

struct FieldDraft {
    var companyName = "Sparkle Facilities GmbH"
    var siteName = "Cologne HQ"
    var robotLabel = ""
    var channel: IntakeChannel = .app
    var note = ""
    var quantity = 1
}

// MARK: - ViewModel
@MainActor
class ReportComposerViewModel: ObservableObject {
    @Published var selectedAction: ReportMode?
    @Published var draft = FieldDraft()
    @Published var showConfirmation = false
    @Published var confirmationText = ""
    let quickParts = ["Blue scrub pad", "Rear squeegee kit", "Neutral detergent 5L", "Trash flap hinge set", "Caution sticker roll"]
    
    func choose(_ mode: ReportMode) {
        withAnimation(.spring(response: 0.35)) {
            selectedAction = mode
            showConfirmation = false
        }
    }
    
    func send() {
        confirmationText = "Meldung gesendet: \(selectedAction?.rawValue ?? ""). Wir kümmern uns."
        withAnimation(.spring(response: 0.4)) {
            showConfirmation = true
            selectedAction = nil
        }
        draft = FieldDraft()
    }
}

// MARK: - Main View
struct ContentView: View {
    @StateObject private var viewModel = ReportComposerViewModel()
    @State private var pickerItem: PhotosPickerItem?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 20) {
                    headerCard
                    actionButtons
                    if let action = viewModel.selectedAction {
                        composerCard(for: action)
                    }
                    confirmationCard
                }
                .padding(20)
            }
            .background(Color(UIColor.systemBackground))
            .navigationTitle("OpsPilot")
        }
    }

    private var headerCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Schnell melden")
                .font(.system(size: 28, weight: .heavy))
            Text("Große Buttons. Wenig tippen. Klare Rückmeldung.")
                .foregroundStyle(.secondary)
                .font(.subheadline)
            Label("\(viewModel.draft.companyName) · \(viewModel.draft.siteName)", systemImage: "building.2")
                .font(.subheadline.weight(.semibold))
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(20)
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 24))
    }

    private var actionButtons: some View {
        VStack(spacing: 14) {
            ForEach(ReportMode.allCases) { mode in
                Button { viewModel.choose(mode) } label: {
                    HStack(spacing: 14) {
                        Image(systemName: icon(for: mode))
                            .font(.title2)
                            .frame(width: 44, height: 44)
                            .background(.white.opacity(0.2), in: Circle())
                        Text(mode.rawValue)
                            .font(.title3.weight(.bold))
                        Spacer()
                        Image(systemName: "chevron.right")
                    }
                    .padding(16)
                    .frame(maxWidth: .infinity)
                    .background(color(for: mode), in: RoundedRectangle(cornerRadius: 22))
                    .foregroundStyle(.white)
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func composerCard(for mode: ReportMode) -> some View {
        VStack(alignment: .leading, spacing: 16) {
            Text(mode.rawValue)
                .font(.title2.bold())
            
            TextField("Roboter oder Standort", text: $viewModel.draft.robotLabel)
                .textFieldStyle(.roundedBorder)
                .font(.body)

            Picker("Kanal", selection: $viewModel.draft.channel) {
                ForEach(IntakeChannel.allCases) { ch in
                    Text(ch.rawValue).tag(ch)
                }
            }
            .pickerStyle(.segmented)

            if mode == .reorder {
                Picker("Teil", selection: .constant(viewModel.quickParts.first ?? "")) {
                    ForEach(viewModel.quickParts, id: \.self) { Text($0).tag($0) }
                }
                .pickerStyle(.menu)
                Stepper("Menge: \(viewModel.draft.quantity)", value: $viewModel.draft.quantity, in: 1...30)
            }

            TextField(mode == .photo ? "Kurze Notiz" : "Was ist passiert?", text: $viewModel.draft.note, axis: .vertical)
                .textFieldStyle(.roundedBorder)
                .lineLimit(3...5)

            PhotosPicker(selection: $pickerItem, matching: .images) {
                Label("Foto auswählen", systemImage: "camera.fill")
                    .font(.headline)
                    .frame(maxWidth: .infinity)
                    .padding(14)
                    .background(Color(.secondarySystemBackground), in: RoundedRectangle(cornerRadius: 18))
            }

            Button("Senden") { viewModel.send() }
                .font(.title3.weight(.bold))
                .frame(maxWidth: .infinity)
                .padding(14)
                .background(Color(red: 255/255, green: 106/255, blue: 61/255), in: RoundedRectangle(cornerRadius: 10))
                .foregroundStyle(.white)
        }
        .padding(20)
        .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 16))
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }

    private var confirmationCard: some View {
        Group {
            if viewModel.showConfirmation {
                VStack(alignment: .leading, spacing: 10) {
                    Label("Bestätigung", systemImage: "checkmark.circle.fill")
                        .font(.headline)
                        .foregroundStyle(.green)
                    Text(viewModel.confirmationText)
                        .font(.title3.weight(.semibold))
                    Text("Status: Erfasst · Operations benachrichtigt")
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(20)
                .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 24))
                .transition(.scale.combined(with: .opacity))
            }
        }
    }

    private func icon(for mode: ReportMode) -> String {
        switch mode {
        case .problem: return "exclamationmark.triangle.fill"
        case .reorder: return "shippingbox.fill"
        case .photo: return "camera.fill"
        }
    }

    private func color(for mode: ReportMode) -> Color {
        switch mode {
        case .problem: return Color(red: 255/255, green: 106/255, blue: 61/255) // #FF6A3D Accent
        case .reorder: return Color(red: 46/255, green: 58/255, blue: 140/255) // #2E3A8C Primary
        case .photo: return Color.gray
        }
    }
}

#Preview { ContentView() }
