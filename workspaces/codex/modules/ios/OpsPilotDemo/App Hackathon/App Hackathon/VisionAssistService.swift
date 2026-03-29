import Foundation
import Combine

struct VisionMetrics: Decodable {
    let brightness: Double
    let edge_density: Double
}

struct VisionFinding: Decodable, Identifiable {
    let label: String
    let confidence: Double
    let severity: String
    let guidance: String

    var id: String { label + severity }
}

struct VisionResponse: Decodable {
    let status: String
    let robot_id: String?
    let operator_message: String?
    let error: String?
    let findings: [VisionFinding]
    let metrics: VisionMetrics?
}

@MainActor
final class VisionAssistService: ObservableObject {
    @Published var endpointURL = "http://127.0.0.1:8766/analyze"
    @Published var serviceMessage = "Noch kein Vision Check gestartet."
    @Published var findings: [VisionFinding] = []
    @Published var isAnalyzing = false
    @Published var lastMetrics: VisionMetrics?

    func analyzeDemoFrame(robotID: String, imagePath: String) async {
        isAnalyzing = true
        defer { isAnalyzing = false }

        guard let url = URL(string: endpointURL) else {
            serviceMessage = "Vision service URL ungueltig."
            return
        }

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try? JSONSerialization.data(withJSONObject: [
            "image_path": imagePath,
            "robot_id": robotID
        ])
        await perform(request: request)
    }

    func analyzeLiveFrame(robotID: String, jpegData: Data) async {
        isAnalyzing = true
        defer { isAnalyzing = false }

        guard let url = URL(string: endpointURL) else {
            serviceMessage = "Vision service URL ungueltig."
            return
        }

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try? JSONSerialization.data(withJSONObject: [
            "image_base64": jpegData.base64EncodedString(),
            "robot_id": robotID
        ])
        await perform(request: request)
    }

    private func perform(request: URLRequest) async {
        do {
            let (data, _) = try await URLSession.shared.data(for: request)
            let response = try JSONDecoder().decode(VisionResponse.self, from: data)
            findings = response.findings
            lastMetrics = response.metrics
            serviceMessage = response.operator_message ?? response.error ?? "Vision check abgeschlossen."
        } catch {
            findings = []
            lastMetrics = nil
            serviceMessage = "Vision service nicht erreichbar. Auf dem iPhone bitte statt 127.0.0.1 die LAN-IP deines Macs eintragen."
        }
    }
}
