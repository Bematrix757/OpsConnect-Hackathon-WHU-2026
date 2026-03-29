# OpsPilot Field Service OS

## 1. Problemdefinition
Im Feld entstehen jeden Tag kleine operative Probleme, aber sie kommen unstrukturiert rein: per Zuruf, WhatsApp, Foto, Notizzettel oder gar nicht. Das führt dazu, dass Nachbestellungen vergessen werden, gleiche Probleme mehrfach bearbeitet werden und Unternehmen keine zentrale Sicht auf Status, Dringlichkeit und betroffene Standorte haben.

## 2. Zielbild der Lösung
Die ideale realistische Lösung ist ein "Low-Tech Intake, High-Intelligence Routing"-System. Techniker melden in wenigen Sekunden per QR-Code, WhatsApp oder sehr einfacher iPhone-App. Im Hintergrund werden Meldungen in ein einheitliches Datenmodell übersetzt, dedupliziert, priorisiert und für Operations-Teams im Dashboard sowie intern via Slack ausgespielt. Nächste Woche pilotierbar heißt: wenige Eingaben, Fotos statt Formulare, robuste Defaults und ein Dashboard, das sofort Entscheidungen ermöglicht.

## 3. Nutzergruppen
### Techniker im Feld
Wollen Probleme schnell loswerden, ohne neue Software lernen zu müssen. Brauchen große Buttons, klare Sprache und minimale Schreibarbeit.

### Unternehmens-Operations-Team
Muss Meldungen bündeln, priorisieren, Rückfragen klären und Nachbestellungen koordinieren. Braucht Status, Cluster, Dringlichkeit, Historie und klare nächste Aktion.

### Management / Kundenunternehmen
Will Transparenz über Standorte, SLA-Risiken, wiederkehrende Fehler, Bestellbedarf und operative Qualität. Braucht verdichtete Übersichten statt Einzelfall-Chaos.

## 4. User Journeys
### Nachbestellung per QR-Code
1. Techniker scannt QR-Code direkt am Roboter oder Lagerplatz.
2. Es öffnet sich eine Ein-Seiten-Meldemaske mit drei Buttons: "Nachbestellen", "Problem melden", "Foto senden".
3. Der Nutzer tippt auf ein vorbefülltes Teil oder macht ein Foto und ergänzt optional eine Menge.
4. Das System erkennt Firma, Standort, Roboter und meldenden Kanal automatisch.
5. Operations sieht die Meldung im Dashboard als gebündelten Reorder-Cluster.

### Problem-Meldung per WhatsApp
1. Techniker schreibt einfach: "Roboter 12 zieht Wasser, bitte schauen."
2. WhatsApp-Inbound wird an die Intake-Pipeline weitergegeben.
3. AI extrahiert Problemtyp, Priorität, betroffenen Roboter, Standort und eventuellen Teilebedarf.
4. Eine kurze Rückmeldung wird automatisch formuliert: "Verstanden, als Reinigungsqualitätsproblem erfasst. Operations prüft heute."
5. Slack erhält nur relevante verdichtete Alerts.

### Upload per einfacher iPhone-App
1. App startet direkt mit drei großen Aktionen.
2. Techniker wählt "Problem", "Nachbestellung" oder "Foto".
3. Er fotografiert, spricht oder tippt einen Satz.
4. App zeigt nur noch eine Bestätigung: "Gesendet. Wir kümmern uns."
5. Optional erscheint ein Statuschip: "Erfasst", "In Prüfung", "Ersatzteil bestellt".

### Interne Verarbeitung im Dashboard und Slack
1. Dashboard sammelt alle Kanäle in einer einheitlichen Queue.
2. Dedupe-Logik gruppiert ähnliche Meldungen pro Firma, Standort, Robotertyp und Problemklasse.
3. Slack erhält Cluster statt Einzelmeldungen.
4. Operations markiert Aufgaben mit einem Klick als "Kontaktieren", "Route planen", "Bestellt" oder "Erledigt".

## 5. Produktkonzept
### QR-Code Meldeweg
QR-Codes sind an Robotern, Vorratsplätzen oder Servicemapen angebracht. Sie öffnen eine ultra-simple mobile Webmaske mit Kontextdaten.

### WhatsApp Intake
WhatsApp ist der Brückenkanal für oldschool Nutzer. Texte, Fotos und Sprachnachrichten werden in strukturierte Fälle transformiert.

### AI-Klassifizierung
AI ordnet Problemtyp, Priorität, Teilebedarf, Standort und Handlungsempfehlung zu. Regelbasierte Fallbacks sorgen für Robustheit.

### Daten-Normalisierung
Unterschiedliche Begriffe wie "zieht Streifen", "macht Wasser", "squeegee kaputt" landen in derselben Problemklasse.

### Dashboard
Operations-Dashboard zeigt offene Probleme, Nachbestellungen, Cluster, Eskalationen, Kanalverteilung und Firmenvergleich.

### Slack-Integration
Slack dient als interner Decision Feed: kritische Cluster, tägliche Zusammenfassungen, Eskalationen und Freigaben.

### Simple SwiftUI App
Die App fokussiert sich auf drei Aktionen, Kamera, kurze Texte und einen Sendebutton. Kein Account-Zwang im ersten Pilot.

## 6. Datenmodell
Ein pragmatisches einheitliches Meldedatenmodell:

| Feld | Zweck |
| --- | --- |
| `company_id`, `company_name` | Zuordnung zum Kunden |
| `site_name` | Standort / Objekt |
| `robot_id`, `robot_model` | betroffene Einheit |
| `technician_name`, `user_id` | meldeverantwortliche Person |
| `channel` | QR, WhatsApp, App |
| `raw_text` | Originaleingang |
| `normalized_problem_type` | standardisierte Problemklasse |
| `priority` | low, medium, high, critical |
| `photo_urls` | Beleg / visuelle Diagnose |
| `reorder_items` | Teile, Menge, SKU |
| `status` | open, triaged, ordered, resolved |
| `duplicate_group_key` | Bündelung ähnlicher Fälle |
| `ai_summary` | komprimierte AI-Zusammenfassung |
| `recommended_action` | operativ empfohlener nächster Schritt |
| `created_at`, `last_update_at` | SLA und Historie |

## 7. AI-Logik
### WhatsApp bündeln
Eingänge werden pro Firma, Standort, Robot-ID und semantischer Problemklasse geclustert. Ähnliche Texte innerhalb eines Zeitfensters werden nicht als neue Fälle behandelt, sondern als Verstärkung eines bestehenden Clusters.

### Ähnliche Meldungen erkennen
Kombination aus Regelwerk und Embedding-Nähe:
- Regelwerk für harte Signale wie SKU, Robot-ID, Standort, Schlüsselwörter.
- Semantische Ähnlichkeit für freie Texte wie "zieht Wasser" vs. "hinterlässt nasse Spuren".
- Zeitfenster und Statuszustand, damit alte abgeschlossene Fälle nicht wieder vermischt werden.

### Antworten automatisch formulieren
AI nutzt eine feste Antwortstruktur:
1. kurze Bestätigung
2. was erkannt wurde
3. was als Nächstes passiert
4. optional Rückfrage nur wenn absolut nötig

### Mehrere Firmen und Robotertypen mappen
Ein Canonical Layer übersetzt Firmenbegriffe und Roboterspezifika auf gemeinsame Felder wie `battery_or_power_issue`, `consumable_reorder`, `mechanical_blockage`, `cleaning_quality_issue`.

## 8. UX-Prinzipien
- 5-Sekunden-Bedienung statt Formularlogik
- Große Tasten und lesbare Sprache
- Foto zuerst, Text optional
- Auto-Erkennung von Standort und Gerät
- Bestätigung statt komplexem Workflow
- Kein Fachjargon, keine Menübäume
- Offline-tolerante Zwischenspeicherung in der App

## 9. Hackathon Optimierung
Um "wow" und operativen Hebel zu kombinieren, sollten wir gezielt diese Differenzierer einbauen:
- Cross-channel dedupe: WhatsApp, QR und App landen im selben Cluster.
- AI reorder bundling: gleiche Ersatzteile über mehrere Firmen oder Touren werden zu Bestellpaketen verdichtet.
- SLA Radar: zeigt, welche offenen Fälle heute operativ kippen könnten.
- Fleet memory: System erkennt Wiederholungsfehler pro Robotermodell und schlägt präventive Aktionen vor.
- Photo triage: einfache Bildanalyse erkennt ausgelaufenes Wasser, verbrauchte Pads oder blockierte Mechanik.
- One-tap technician feedback: automatische Statusrückmeldung zurück an den Feldnutzer.
- Executive mode: Management sieht nur Cluster, Kostenrisiko, Stillstand und Kundenwirkung.

Das ist hackathon-stark, weil es nicht nur ein "Ticketing Tool" ist, sondern ein echtes Operations OS für Milliarden-Euro-Service-Netzwerke.

## 10. SwiftUI App-Konzept
### Hauptscreens
- Home mit drei großen Kacheln
- Problem aufnehmen
- Nachbestellung senden
- Bestätigung / Status

### Wichtigste Buttons und Funktionen
- `Problem melden`
- `Nachbestellen`
- `Foto hochladen`
- `Per Sprache beschreiben`
- `Senden`

### Upload-Flow
Home -> Aktion wählen -> Foto oder Kurztext -> optional Menge -> Senden -> Bestätigung.

### Navigation
Eine einzige `NavigationStack`, kein tiefer Menübaum. Alles ist in maximal zwei Schritten erreichbar.

## 11. Dashboard-Konzept
Unternehmen brauchen fünf Kernansichten:
- Offene Probleme mit Priorität, Status, Kanal, Techniker, Standort
- Nachbestellungen mit SKU, Menge, Bündelungspotenzial, Status
- Problemcluster mit Wiederholungshäufigkeit und empfohlener Maßnahme
- Firmen- und Standortübersicht mit SLA-Risiken
- Slack-relevante Alerts für kritische Fälle oder starke Muster

## 12. Technische Architektur
- iPhone-App: SwiftUI, `NavigationStack`, `PhotosPicker`, lokale Draft-Speicherung
- Backend: FastAPI
- Datenbank: SQLite für Pilot, später Postgres
- WhatsApp-Anbindung: Twilio WhatsApp Sandbox oder Meta Cloud API
- Slack-Anbindung: Incoming Webhooks oder Slack App Bot
- AI-Verarbeitung: LLM für Structuring plus regelbasierte Fallbacks; optional OpenCV für Foto-Hinweise
- Dashboard/Web-App: statisches HTML/JS für Hackathon-Demo, später React oder Next.js

## 13. Priorisierung
Der größte operative Hebel liegt in der Kombination aus WhatsApp Intake plus AI-Normalisierung plus Dashboard-Cluster. Warum? Weil damit sofort die größte Dunkelziffer unstrukturierter Feldmeldungen sichtbar wird, ohne Nutzerverhalten radikal ändern zu müssen.

## 14. Risiken
- Adoption: Wenn die erste Eingabe zu kompliziert ist, wird das System ignoriert.
- Datenqualität: Falsche Robot-ID oder unklare Fotos schwächen Automatisierung.
- Nutzerverhalten: Manche Nutzer schicken weiter Freitext ohne Kontext.
- Integration: WhatsApp-Policies, Slack-Rechte und Medien-Uploads brauchen saubere Pilot-Setups.

## 15. Konkrete Empfehlung
Als Erstes bauen:
1. WhatsApp und QR Intake
2. Standardisiertes Incident-Datenmodell
3. Dashboard mit Cluster- und Prioritätslogik

Schnellster Test:
Pilot mit 5 bis 10 Technikern und 2 Kundenstandorten. Erfolgskriterium ist nicht nur App-Nutzung, sondern wie viele Feldprobleme erstmals zentral sichtbar und gebündelt werden.

Was nächste Woche echten Mehrwert liefert:
Ein täglicher Operations-Feed, der offene Probleme, kritische Cluster und gebündelte Nachbestellungen zeigt. Schon das spart Koordination, reduziert Doppelarbeit und gibt Management erstmals Transparenz.
