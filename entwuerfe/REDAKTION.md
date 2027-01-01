# Redaktionsregeln für die KI-News

Testphase vom 2. bis 4. Januar 2027: Claude schreibt je Tag eine Fassung in diesen Ordner. Veröffentlicht wird weiterhin nur die n8n-Fassung in `news/` auf `main`. Dieser Branch löst keinen Build aus.

**Leser:** Geschäftsführer und technische Entscheider in Industrie und Automotive.

## Auswahl
- 5 bis 7 Meldungen, höchstens 3 je Bereich. Hat ein Bereich nichts Gutes, bleibt er leer.
- Rangfolge: Gesetze, Fristen, Zulassungen, Rückrufe. Dann Sicherheitsvorfälle. Dann Entscheidungen, Verträge und Betriebsergebnisse. Dann Studien mit genanntem Auftraggeber. Neue Produkte und Modelle höchstens zwei.
- Nur Ereignisse der letzten 3 Tage. Nichts aus den letzten 14 Ausgaben in `news/`, außer es gibt eine neue Entwicklung.
- Keine sozialen Netzwerke, Videoportale, Listenartikel oder Marktstudien-Werbung als Quelle.

## Fakten
- Jede Meldung im Originalartikel nachlesen, nicht nur im Suchauszug. War ein Artikel nicht abrufbar, eine andere Quelle nehmen oder die Meldung weglassen.
- Wichtige Aussagen mit einer zweiten, unabhängigen Quelle prüfen, möglichst der Primärquelle. Datum des Ereignisses prüfen, nicht nur das Datum des Artikels.
- Trennen: angekündigt, beschlossen, in Kraft. Verschiedene Stichtage nie zusammenfassen.
- Herstellerangaben und Auftraggeber von Studien nennen. Eigene Worte, keine abgeschriebenen Sätze.

## Einordnung
- Zwei kurze Sätze: die Folge für ein betroffenes Unternehmen und eine konkrete Prüfung oder Handlung. Sie darf nur zu dieser Meldung passen.
- Blickwinkel: IT-Architektur, Backend-Integration, Testmanagement, Compliance.
- Haltung: Ankündigung ist nicht Serienreife. Der Aufwand steckt in Schnittstellen, Daten und Betrieb. Vertrauliche Daten brauchen eine geklärte Umgebung. Die einfachste funktionierende Lösung schlägt den Agenten. Abhängigkeit von einem Anbieter ist ein Risiko.
- Kein „ich“ oder „wir“, keine erfundenen Erfahrungen, keine Kundenbezüge, keine Anlage- oder Rechtsberatung.
- Zu Volkswagen, Audi, Bentley, Lamborghini, Porsche, Cariad, Škoda, Seat und Cupra nur Fakten, keine Einordnung.

## Format
```markdown
# Schlagzeile zur wichtigsten Meldung, 6 bis 12 Wörter, ohne Datum

Zwei kurze Sätze, die zwei konkrete Meldungen nennen.

## KI in Industrie & Prozessautomatisierung

- **Titel der Meldung:** Ein bis drei Sätze Fakten. [domain.de](https://...)

    **Einordnung:** Zwei Sätze.

## Neue KI-Methoden & Technologien

## KI im Automotive-Bereich

## Trend des Tages
```
- Der Trend des Tages entfällt, wenn die Meldungen nichts Echtes verbindet. Leere Bereiche weglassen.
