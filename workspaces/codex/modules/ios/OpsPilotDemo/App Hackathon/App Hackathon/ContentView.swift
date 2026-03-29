import SwiftUI

struct ContentView: View {
    @StateObject private var viewModel = ReportComposerViewModel()
    @StateObject private var visionService = VisionAssistService()
    @StateObject private var cameraCoordinator = CameraFrameCoordinator()
    @State private var liveVisionEnabled = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 20) {
                    if viewModel.isAuthenticated {
                        robotHeaderCard
                        robotInfoCard
                        actionButtons

                        if let selectedAction = viewModel.selectedAction {
                            actionComposer(for: selectedAction)
                        }
                    } else {
                        qrEntryCard
                    }

                    confirmationCard
                }
                .padding(20)
            }
            .background(
                LinearGradient(
                    colors: [Color(red: 0.97, green: 0.95, blue: 0.91), Color(red: 0.89, green: 0.95, blue: 1.0)],
                    startPoint: .topLeading,
                    endPoint: .bottomTrailing
                )
                .ignoresSafeArea()
            )
            .navigationTitle("OpsPilot")
            .onAppear {
                cameraCoordinator.onFrame = { jpegData in
                    guard liveVisionEnabled, viewModel.selectedAction == .liveVision else { return }
                    Task {
                        await visionService.analyzeLiveFrame(
                            robotID: viewModel.availableRobot.id,
                            jpegData: jpegData
                        )
                    }
                }
            }
        }
    }

    private var qrEntryCard: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("QR-Scan erkannt")
                .font(.largeTitle.bold())
            Text("Bitte gib deine 4-stellige Techniker-ID ein. Danach siehst du direkt den gescannten Cleaning-Roboter und kannst eine Aktion auswaehlen.")
                .foregroundStyle(.secondary)

            VStack(alignment: .leading, spacing: 8) {
                Text("Techniker-ID")
                    .font(.headline)
                TextField("1234", text: $viewModel.draft.technicianPin)
                    .keyboardType(.numberPad)
                    .textFieldStyle(.roundedBorder)
            }

            Button("Weiter") {
                viewModel.unlockFromQr()
            }
            .disabled(!viewModel.canUnlock)
            .font(.title3.weight(.bold))
            .frame(maxWidth: .infinity)
            .padding()
            .background(viewModel.canUnlock ? Color.black : Color.gray.opacity(0.4), in: RoundedRectangle(cornerRadius: 22, style: .continuous))
            .foregroundStyle(.white)

            Text("Demo PINs: 4821, 1104, 7735")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(22)
        .background(.white.opacity(0.9), in: RoundedRectangle(cornerRadius: 28, style: .continuous))
    }

    private var robotHeaderCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Hallo \(viewModel.draft.technicianName)")
                .font(.largeTitle.bold())
            Text("Du bist ueber den QR-Code direkt beim richtigen Roboter gelandet.")
                .foregroundStyle(.secondary)
            Label(viewModel.draft.companyName, systemImage: "building.2")
                .font(.headline)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(20)
        .background(.white.opacity(0.88), in: RoundedRectangle(cornerRadius: 28, style: .continuous))
    }

    private var robotInfoCard: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text("Gescanter Roboter")
                .font(.title2.bold())

            infoRow(label: "Modell", value: viewModel.availableRobot.model)
            infoRow(label: "Typnummer", value: viewModel.availableRobot.typeNumber)
            infoRow(label: "Location", value: viewModel.availableRobot.location)
            infoRow(label: "Status", value: viewModel.availableRobot.status)
            infoRow(label: "Batterie", value: "\(viewModel.availableRobot.batteryLevel)%")
            infoRow(label: "Letzter Service", value: viewModel.availableRobot.lastService)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(20)
        .background(.white.opacity(0.92), in: RoundedRectangle(cornerRadius: 28, style: .continuous))
    }

    private var actionButtons: some View {
        VStack(spacing: 14) {
            ForEach(TechnicianAction.allCases) { action in
                Button {
                    viewModel.choose(action)
                } label: {
                    HStack(spacing: 14) {
                        Image(systemName: icon(for: action))
                            .font(.title2)
                        VStack(alignment: .leading, spacing: 4) {
                            Text(action.rawValue)
                                .font(.title3.weight(.semibold))
                            Text(subtitle(for: action))
                                .font(.footnote)
                                .foregroundStyle(.white.opacity(0.84))
                        }
                        Spacer()
                    }
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(color(for: action), in: RoundedRectangle(cornerRadius: 24, style: .continuous))
                    .foregroundStyle(.white)
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func actionComposer(for action: TechnicianAction) -> some View {
        VStack(alignment: .leading, spacing: 16) {
            Text(action.rawValue)
                .font(.title2.bold())

            if action == .liveVision {
                Text("Die Kamera oder ein Live-Frame kann an einen Python/OpenCV-Service gesendet werden, der Objekte und Auffaelligkeiten erkennt und dir sofort eine Handlungsempfehlung zurueckgibt.")
                    .foregroundStyle(.secondary)
            } else if action == .statusCheck {
                Text("Update den aktuellen Zustand des Roboters direkt nach deinem Check.")
                    .foregroundStyle(.secondary)
            } else {
                Text("Kurze Eingabe reicht. Wir halten den Flow extra einfach.")
                    .foregroundStyle(.secondary)
            }

            Picker("Kanal", selection: $viewModel.draft.channel) {
                ForEach(IntakeChannel.allCases) { channel in
                    Text(channel.rawValue).tag(channel)
                }
            }
            .pickerStyle(.segmented)

            if action == .liveVision {
                TextField("Vision Service URL", text: $visionService.endpointURL)
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.URL)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
            }

            if action == .reorder {
                Picker("Teil", selection: .constant(viewModel.quickParts.first ?? "")) {
                    ForEach(viewModel.quickParts, id: \.self) { part in
                        Text(part).tag(part)
                    }
                }
                .pickerStyle(.menu)
                Stepper("Menge: \(viewModel.draft.quantity)", value: $viewModel.draft.quantity, in: 1...30)
            }

            if action != .directCall && action != .liveVision {
                TextField(placeholder(for: action), text: $viewModel.draft.message, axis: .vertical)
                    .textFieldStyle(.roundedBorder)
                    .lineLimit(3...5)
            }

            if action == .liveVision {
                visionAssistCard
            } else if action == .problemReport || action == .statusCheck {
                Text("Foto-Upload bleibt fuer Problem und Status Check verfuegbar.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }

            Button(buttonTitle(for: action)) {
                if action == .liveVision {
                    liveVisionEnabled.toggle()
                } else {
                    viewModel.send()
                }
            }
            .font(.title3.weight(.bold))
            .frame(maxWidth: .infinity)
            .padding()
            .background(Color.black, in: RoundedRectangle(cornerRadius: 22, style: .continuous))
            .foregroundStyle(.white)
        }
        .padding(20)
        .background(.white.opacity(0.92), in: RoundedRectangle(cornerRadius: 28, style: .continuous))
    }

    private var confirmationCard: some View {
        Group {
            if viewModel.showConfirmation {
                VStack(alignment: .leading, spacing: 10) {
                    Label("Bestaetigung", systemImage: "checkmark.circle.fill")
                        .font(.headline)
                        .foregroundStyle(.green)
                    Text(viewModel.confirmationText)
                        .font(.title3.weight(.semibold))
                    Text("Der Roboterbezug bleibt erhalten, weil du ueber den QR-Scan eingestiegen bist.")
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(20)
                .background(.white.opacity(0.92), in: RoundedRectangle(cornerRadius: 28, style: .continuous))
            }
        }
    }

    private var visionAssistCard: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label("Live Vision Analyse", systemImage: "video.badge.waveform")
                .font(.headline)
            Text("Hackathon-Prototyp: Die App spricht einen lokalen Python/OpenCV-Service an, der den Kameraframe analysiert.")
                .foregroundStyle(.secondary)
            Text("Auf dem iPhone statt 127.0.0.1 bitte die LAN-IP deines Macs eintragen, z. B. http://192.168.x.x:8766/analyze")
                .font(.footnote)
                .foregroundStyle(.secondary)

            ZStack(alignment: .topLeading) {
                LiveCameraFeed(coordinator: cameraCoordinator)
                    .frame(height: 260)
                    .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))

                VStack(alignment: .leading, spacing: 8) {
                    Text(liveVisionEnabled ? "Live Analyse aktiv" : "Live Analyse pausiert")
                        .font(.caption.weight(.bold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(.black.opacity(0.7), in: Capsule())
                        .foregroundStyle(.white)

                    if let metrics = visionService.lastMetrics {
                        Text("Brightness \(Int(metrics.brightness)) • Edge \(Int(metrics.edge_density))")
                            .font(.caption)
                            .padding(.horizontal, 10)
                            .padding(.vertical, 6)
                            .background(.black.opacity(0.7), in: Capsule())
                            .foregroundStyle(.white)
                    }
                }
                .padding(12)
            }

            Text(visionService.serviceMessage)
                .font(.subheadline.weight(.semibold))

            if visionService.isAnalyzing {
                ProgressView("Analysiere Bild...")
            }

            ForEach(visionService.findings) { finding in
                VStack(alignment: .leading, spacing: 4) {
                    Text("\(finding.label) • \(Int(finding.confidence * 100))%")
                        .font(.subheadline.weight(.bold))
                    Text(finding.guidance)
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(12)
                .background(Color.black.opacity(0.05), in: RoundedRectangle(cornerRadius: 16, style: .continuous))
            }
        }
    }

    private func infoRow(label: String, value: String) -> some View {
        HStack {
            Text(label)
                .foregroundStyle(.secondary)
            Spacer()
            Text(value)
                .fontWeight(.semibold)
        }
    }

    private func icon(for action: TechnicianAction) -> String {
        switch action {
        case .problemReport:
            return "exclamationmark.triangle.fill"
        case .statusCheck:
            return "checklist.checked"
        case .directCall:
            return "phone.fill"
        case .companyMessage:
            return "message.fill"
        case .reorder:
            return "shippingbox.fill"
        case .liveVision:
            return "video.fill"
        }
    }

    private func color(for action: TechnicianAction) -> Color {
        switch action {
        case .problemReport:
            return Color(red: 0.84, green: 0.31, blue: 0.26)
        case .statusCheck:
            return Color(red: 0.07, green: 0.49, blue: 0.43)
        case .directCall:
            return Color(red: 0.18, green: 0.2, blue: 0.26)
        case .companyMessage:
            return Color(red: 0.41, green: 0.28, blue: 0.74)
        case .reorder:
            return Color(red: 0.15, green: 0.51, blue: 0.86)
        case .liveVision:
            return Color(red: 0.05, green: 0.39, blue: 0.63)
        }
    }

    private func subtitle(for action: TechnicianAction) -> String {
        switch action {
        case .problemReport:
            return "Stoerung, Defekt oder Auffaelligkeit melden"
        case .statusCheck:
            return "Roboterdaten nach dem Check aktualisieren"
        case .directCall:
            return "Sofort bei der Firma oder Leitstelle anrufen"
        case .companyMessage:
            return "Kurze Nachricht direkt an die Firma senden"
        case .reorder:
            return "Verbrauchsmaterial oder Ersatzteile anfordern"
        case .liveVision:
            return "Kamera-Check mit Python OpenCV fuer schnelle Bilderkennung"
        }
    }

    private func placeholder(for action: TechnicianAction) -> String {
        switch action {
        case .problemReport:
            return "Welches Problem hast du gesehen?"
        case .statusCheck:
            return "Was ist dein Update zum Roboterstatus?"
        case .directCall:
            return ""
        case .companyMessage:
            return "Welche Nachricht soll an die Firma gehen?"
        case .reorder:
            return "Optionaler Hinweis zur Nachbestellung"
        case .liveVision:
            return ""
        }
    }

    private func buttonTitle(for action: TechnicianAction) -> String {
        switch action {
        case .problemReport:
            return "Problem senden"
        case .statusCheck:
            return "Status speichern"
        case .directCall:
            return "Anruf vorbereiten"
        case .companyMessage:
            return "Nachricht senden"
        case .reorder:
            return "Nachbestellung senden"
        case .liveVision:
            return liveVisionEnabled ? "Live Analyse pausieren" : "Live Analyse starten"
        }
    }
}

#Preview {
    ContentView()
}
