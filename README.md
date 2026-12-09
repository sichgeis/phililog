# Phililog

Das gemeinsame Familien-Logbuch für ein Baby als Smartphone-Web-App: Gewicht und Körperlänge mit Einordnung in WHO-/KiGGS-Referenzen, dazu Stillen, Fläschchen, Wickeln, Temperatur und Aktivitäten mit optionalem Befinden. Dazu kommen ein gemeinsames Logbuch mit Filtern und CSV-Export, ein Tagesbericht nach Kalenderwochen und als getrenntes Modul kleine Spiele.

[App öffnen](https://sichgeis.github.io/phililog/) · [GOALS.md](GOALS.md) beschreibt, wofür Phililog da ist und wie wir Einfachheit gegen zusätzliche Mechanismen abwägen.

Die App läuft auf GitHub Pages mit Supabase für Anmeldung und geschützte gemeinsame Datenhaltung. Nur zwei freigeschaltete Konten haben Zugriff; das Repository ist öffentlich, die Logbucheinträge nicht.

## Lokal starten

Voraussetzung: Node.js ab 22.12.

```sh
npm ci
cp .env.example .env.local   # öffentliche Supabase-URL und Publishable-Key eintragen
npm run dev                  # http://127.0.0.1:5173
```

Ohne Supabase-Konfiguration zeigt die App eine Einrichtungsseite. Eine lokale Supabase-Testinstanz mit synthetischen Konten beschreibt [docs/operations.md](docs/operations.md).

## Prüfen

```sh
npm run check
```

Führt Fachlogik- und DOM-Tests, TypeScript-Prüfung und Produktionsbuild aus. Die CI `Check` führt bei Push und PR zusätzlich die Zugriffs- und Restore-Tests gegen eine isolierte lokale Supabase aus. Ein Merge veröffentlicht nichts; Veröffentlichungen sind ein ausdrücklicher Release-Cut.

## Dokumentation

Quellcode und Tests sind die Quelle der Wahrheit; GitHub-Issues und gemergte Pull Requests enthalten Aufgaben, Pläne und Nachweise.

| Dokument | Inhalt |
| --- | --- |
| [GOALS.md](GOALS.md) | Zweck, Abwägungen und Nicht-Ziele |
| [AGENTS.md](AGENTS.md) | Arbeitsweise, Leitplanken, Checks, Issue-/PR-/Release-Regeln (`CLAUDE.md` importiert sie über `@AGENTS.md`) |
| [docs/architecture.md](docs/architecture.md) | Vertrauensgrenze, Zugriffsschutz und Idempotenz |
| [docs/operations.md](docs/operations.md) | Einrichtung, Migrationen, Release-Cut, Rückfall, Sicherung und Wiederherstellung |

## Lizenz

Noch nicht festgelegt.
