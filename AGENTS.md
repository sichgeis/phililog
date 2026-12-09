# Arbeiten an Phililog

Phililog ist eine Smartphone-Web-App (PWA) auf GitHub Pages mit Supabase als gemeinsamer, geschützter Datenhaltung für das Familien-Logbuch eines Babys.

## Einstieg

Lies [README](README.md) zur Orientierung und [GOALS](GOALS.md) für Zweck und Abwägungen. Für Datenfluss und Zugriffsschutz [docs/architecture.md](docs/architecture.md), für Migrationen, Veröffentlichung, Sicherung und Wiederherstellung [docs/operations.md](docs/operations.md). Das gewünschte Verhalten ergibt sich aus GitHub-Issue, Quellcode und Tests. Prüfe den Git-Status (Branch, staged, unstaged, untracked) und bewahre fremde Änderungen.

## Code, Tests und Dokumentation

Die meisten Codeänderungen brauchen keine Doku-Änderung; Quellcode und Tests sind die Quelle der Wahrheit.

- **Ziele:** [GOALS.md](GOALS.md) ist der Maßstab für Änderungen und Abwägungen. Änderungen daran nur mit ausdrücklicher Freigabe des Projektinhabers des genauen Wortlauts.
- **Verhaltensänderungen:** Gewünschtes Verhalten in Code und gezielten Tests ausdrücken. Die kleinste nutzbare Einheit umsetzen.
- **Optionale Doku (nur bei echtem Bedarf, nie als leere Platzhalter):**
  - `docs/decisions.md`: Nur anlegen, wenn der Projektinhaber ausdrücklich eine nicht offensichtliche Architektur- oder Produktleitplanke festlegt, die man aus Code und Tests falsch erraten, neu verhandeln oder „reparieren“ könnte (2–4 Zeilen, nur aktueller Stand, Links auf erzwingende Quellen und Issue/PR; bei Änderung an Ort und Stelle umschreiben oder entfernen, nie anhängen).
  - [docs/architecture.md](docs/architecture.md): Aktualisieren, wenn sich echte System- oder Sicherheitsgrenzen ändern.
  - [docs/operations.md](docs/operations.md): Aktualisieren, wenn sich Einrichtung, Migration, Veröffentlichung, Sicherung, Wiederherstellung oder Diagnose tatsächlich ändern.
- **Kein Prozessballast in Git:** Keine Feature-Specs in Prosa, `FEATURES.md`, Feld-/Methodenaufzählungen, erzählter Kontrollfluss, Umsetzungspläne, Recherchenotizen, Laufprotokolle oder datierten Freigabenachweise. Issue und Pull Request tragen Pläne, Fortschritt, Entscheidungen und bereinigte Nachweise. Der letzte spec-getriebene Stand trägt den Tag `pre-lean-balance`.
- **Inline-Kommentare:** Standardmäßig keine. 1–4 Zeilen nur für eine Einschränkung, externe Eigenheit oder Invariante, die der Code nicht zeigt.
- **Sprache:** Dokumentation, Issues und PRs auf Deutsch.

## Leitplanken

- **Plattform:** Eine PWA auf GitHub Pages mit Supabase Free (Auth und PostgreSQL). Kein eigenes Backend, keine nativen Apps, keine kostenpflichtigen Tarife oder Zusatzdienste (Budget 0 €).
- **Zugang:** Höchstens zwei freigeschaltete Konten (eines je Rolle) über `private.members`; öffentliche Registrierung und anonyme Anmeldung bleiben aus. Row Level Security schützt alle Familiendaten; App-Code und Anmeldeseite dürfen öffentlich sein.
- **Schlüssel:** Im Frontend und in GitHub-Variablen nur Projekt-URL und Publishable-/Anon-Key. Administrative Schlüssel, Tokens und Passwörter nie in Web-App oder Repository.
- **Datensparsamkeit:** Keine Werbe-, Analyse- oder Tracking-Dienste, keine externen Schriftarten.
- **Migrationen:** Veröffentlichte Migrationen werden nie geändert; neue Migrationen sind additiv und halten ältere Clients lauffähig. Die Datenbank wird vor dem passenden Client produktiv aktualisiert ([docs/operations.md](docs/operations.md)).

## Issues, PRs und Releases

- **Issues:** GitHub-Issues für geparkte Ideen, Fehler, mehrstufige Arbeit oder offene Entscheidungen. Kleine, klare Einzeländerungen brauchen kein Issue. Verknüpfte Issues mit `Closes #N` schließen. Keine Jira-Referenzen. Das Repository ist öffentlich: Issues und PRs neutral formulieren, ohne Namen, Messwerte oder Betriebsdetails.
- **Branches und PRs:** Auf einem Branch arbeiten und einen Pull Request gegen `main` mit kurzer Zusammenfassung öffnen: was, warum, was geprüft wurde (oder nicht). Squash-Merge hält `main` linear.
- **End-to-end delivery (default):** Eine beauftragte Änderung wird durchgängig geliefert, sofern der Projektinhaber nicht ausdrücklich beim PR anhalten will: mit gezielten Tests umsetzen, lokale Checks ausführen, PR öffnen, unabhängiges Code-Review (anderes Modell oder frischer Agent-Durchgang) durchführen, echte Befunde beheben, Checks wiederholen, auf die CI warten und per Squash nach `main` mergen. Die Lieferung endet mit dem Merge; Veröffentlichen ist ein Release-Cut. Ebenfalls beim PR anhalten, wenn der Projektinhaber eine Änderung zurückhält oder eine fehlende Entscheidung, eine produktive Migration oder ein manueller Betriebsschritt seine Entscheidung braucht.
- **Releases (expliziter Release-Cut):** Ein Merge nach `main` veröffentlicht nichts. Produktive Migrationen und die Veröffentlichung auf GitHub Pages erfolgen nur auf ausdrückliche Anweisung des Projektinhabers. Releases sind datierte Tags (`YYYY-MM-DD`, am selben Tag `.2`, `.3`, Europe/Berlin), erstellt mit `scripts/release.py`, das anschließend den manuellen Workflow „Publish GitHub Pages“ startet; siehe [docs/operations.md](docs/operations.md).

## Prüfen

Vor jedem Pull Request:

```sh
npm run check
```

Bei Änderungen an Migrationen, RLS, RPCs oder Sicherung zusätzlich gegen die lokale Docker-Supabase (Einrichtung in [docs/operations.md](docs/operations.md)):

```sh
node scripts/test-local-supabase.mjs
node scripts/test-restore.mjs
node scripts/test-restore.mjs --legacy-identities
```

Die CI führt beides bei Push und PR aus. Nie eine nicht ausgeführte Prüfung als bestanden melden. DOM-Tests ersetzen keine Prüfung auf echten Geräten.

## Datenschutz und Geheimnisse

- Nie Geheimnisse, Zugangsdaten, Supabase-Projektkennungen, Familiendaten, Messwerte, Sicherungen oder Ausführungsquittungen committen. Beispiele, Tests und lokale Testinstanzen verwenden ausschließlich erfundene Daten; nie gegen echte Familiendaten testen.
- Öffentliche Texte nutzen neutrale Rollen (Person A/B, Bezugsperson). Die historischen technischen Rollenwerte in Migrationen, Code und Tests bleiben aus Kompatibilität mit der Produktion erhalten; ändern nur mit eigener Migration und Kompatibilitätsplan. Vertraute Anzeigenamen kommen zur Laufzeit aus geschützter Konfiguration.
- Die Git-Historie wurde bereinigt. Nur frische Klone verwenden, nie alte Branches oder Referenzen pushen und kein Force-Push ohne ausdrücklichen Auftrag.
- Keine produktiven Datenbank- oder Deploy-Aktionen ohne ausdrückliche Anweisung.
