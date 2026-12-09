# Betrieb

Phililog besteht aus einer statischen Oberfläche auf GitHub Pages und einem Supabase-Free-Projekt (Auth und PostgreSQL) in einer EU-Region. Es gibt kein eigenes Backend. Projektkennung, Zugangsdaten, Sicherungen und Ausführungsquittungen liegen ausschließlich außerhalb von Git.

## Lokale Entwicklung mit Supabase

Voraussetzungen: Node.js ab 22.12 und Docker. Betrifft nur den eigenen Rechner.

```sh
npm ci
node scripts/start-test-supabase.mjs              # nur einmalig für eine leere lokale Testdatenbank
node scripts/test-local-supabase.mjs --configure-preview   # synthetische Konten, schreibt .env.local
npm run dev
npx supabase@2.117.0 stop                         # Daten bleiben erhalten
```

Eine bereits eingerichtete Instanz mit `npx supabase@2.117.0 start` starten. `start-test-supabase.mjs` wendet jede Migration samt Nachweis transaktional an und bricht bei vorhandenen Phililog-Tabellen ab; es ist kein Reset. `supabase db reset` löscht lokale Daten und ist kein normaler Startschritt. Bestehende lokale Instanzen erhalten fehlende Migrationen 017–019 und 023 über `scripts/apply-local-game-migration.mjs` bzw. `scripts/apply-local-caregiver-migration.mjs`; andere fehlende Migrationen transaktional einspielen, in `supabase_migrations.schema_migrations` erfassen und den Schemacache erneuern. Für eine lokale Instanz mit alten Rollenwerten `node scripts/test-local-supabase.mjs --existing-local-identities` verwenden. Der Zugriffstest leert den lokalen Spielstand vorübergehend und stellt ihn wieder her; währenddessen nicht in der lokalen Vorschau spielen. Lokal ausschließlich erfundene Daten erfassen.

## Ersteinrichtung

1. Supabase: Free-Organisation und Free-Projekt in einer EU-Region anlegen, keine kostenpflichtigen Funktionen.
2. Migrationen aus `supabase/migrations/` aufsteigend jeweils einmal transaktional ausführen.
3. Unter Authentication öffentliche Registrierung und anonyme Anmeldung deaktivieren. Zwei Benutzer administrativ mit bestätigter E-Mail anlegen; ihre UUIDs mit den im Schema definierten Rollenwerten in `private.members` eintragen. Weitere Auth-Benutzer erhalten dadurch keinen Zugriff.
4. Anzeige der Bezugspersonen privat konfigurieren: `scripts/configure-caregivers.sql` administrativ mit den psql-Variablen `caregiver_a_user_id` und `caregiver_b_user_id` ausführen. UUIDs und Namen nie in öffentliche Dateien schreiben.
5. GitHub: unter Settings → Pages als Quelle „GitHub Actions“ wählen; unter Actions-Variablen ausschließlich `VITE_SUPABASE_URL` und `VITE_SUPABASE_PUBLISHABLE_KEY` setzen.
6. Nach der ersten Veröffentlichung die Pages-URL als Site URL in Supabase eintragen und Anmeldung, RLS und Bearbeiten mit beiden Konten prüfen.

Passwörter setzt ein Projektadministrator administrativ zurück. Bei verlorenem Gerät den Zugang sperren; eine entfernte Mitgliedschaft entzieht den Datenzugriff auch bei gültigem Token.

## Administrativer Zugang

Für Migrationen per Management API einen Supabase-Access-Token mit Ablaufdatum erstellen, auf das Projekt und Database/Migrations Read-write beschränkt. Fehlt die Projekteingrenzung, vor Verwendung eines kontoweiten Classic-Tokens erst klären. Einrichten und prüfen:

```sh
PHILILOG_SUPABASE_PROJECT=<projektkennung> python3 scripts/setup-supabase-access.py          # Token verdeckt eingeben
PHILILOG_SUPABASE_PROJECT=<projektkennung> python3 scripts/setup-supabase-access.py --check
```

Das Skript prüft nur lesend (`SELECT 1`) und speichert den Token erst nach Erfolg unter `~/.config/phililog/supabase-access-token` (Verzeichnis 0700, Datei 0600); ein vorhandener Token bleibt bei fehlgeschlagener Prüfung erhalten. `--check` beweist keine Schreibrechte. Widerruf und Erneuerung in den Supabase-Access-Token-Einstellungen. Token nie in Chat, Befehlsargumente, Vite- oder GitHub-Variablen kopieren.

## Release-Cut

Nur auf ausdrückliche Anweisung des Projektinhabers, von einem sauberen `main` gleich `origin/main` mit grüner CI `Check`:

1. **Fehlende Migration zuerst.** Neue Migrationen produktiv einspielen, bevor der passende Client erscheint (siehe unten).
2. **Veröffentlichen.**

   ```sh
   python3 scripts/release.py            # Probelauf: Checks und nächster Tag
   python3 scripts/release.py --publish  # Tag + GitHub-Release, startet „Publish GitHub Pages“ auf main
   ```

   Der Workflow testet, baut mit Basispfad `/phililog/` und veröffentlicht `https://sichgeis.github.io/phililog/`.
3. **Prüfen.** Öffentliche App und neue Assets erreichbar; anonymer REST-Zugriff auf Logbuch und Profil wird mit HTTP 401 abgewiesen. Keine produktiven Testeinträge anlegen.

## Produktive Migration

- Nur tatsächlich fehlende Migrationen anwenden, jeweils in einer Transaktion über den administrativen Zugang. Vorher Schema und Migrationsstand abgleichen; kein pauschales `db push` auf die unvollständige historische CLI-Migrationsliste.
- Vorher die betroffenen Tabellen in eine private interne Sicherung kopieren (ohne Browserrechte) und danach Bestand, RLS und Policies vergleichen. Dateiname, SHA-256, Zeitpunkt und Ergebnis privat protokollieren, nie im Repository.
- Danach bei Bedarf den Schemacache aktualisieren: `NOTIFY pgrst, 'reload schema';`
- „Spalte existiert bereits“ ist Anlass zum Abgleich, nicht zum Wiederholen. **Migration 008 (einmalige Bestandskorrektur) nie erneut ausführen.**
- Spielstand-Formate: Jede Formatänderung braucht eine neue Migration und einen bestandenen Test mit allen historischen Fixtures unter `tests/fixtures/`; Fixtures ergänzen, nie überschreiben. Neue Regelversionen verarbeiten offene ältere Vorgänge weiterhin nach deren ursprünglichen Regeln.

## Rückfall

- Vor der Veröffentlichung bleibt der alte Client aktiv; eine fehlgeschlagene Migration wird transaktional zurückgerollt. Additive Migrationen dürfen bei einem Client-Rückfall stehen bleiben; neue Daten bleiben gespeichert, auch wenn ein älterer Client sie (z. B. eine neue Ereignisart) nicht anzeigt.
- Nach der Veröffentlichung nur einen geprüften kompatiblen Stand erneut veröffentlichen, z. B. den vorherigen Release-Tag (Pages-Workflow manuell auf diesem Ref starten, sofern die Umgebungsregeln es erlauben, sonst einen Revert über `main`). Nie Commits aus der Zeit vor der Historienbereinigung veröffentlichen; deren Clients passen nicht zum Produktionsvertrag.
- Keine Datenrückschreibung, kein Auth-Reset, kein Löschen von Sitzungen, Einträgen oder Spielständen als vermeintliche Reparatur.

## Sicherung und Wiederherstellung

CSV ist ein lesbarer Export ohne UUIDs, Versionen, Einstellungen, Mitgliedschaften und Auth; kein Backup. Supabase Free hat keine automatischen Backups und kann bei Inaktivität pausieren.

Ein vollständiger Sicherungssatz liegt verschlüsselt und zugriffsbeschränkt außerhalb des Repositorys und umfasst:

- Schema und Daten von `public`, `private`, `auth` und `supabase_migrations`: Ereignisse, Einstellungen, Mitgliedschaften und Profile, UUID-Nachweise, private interne Sicherungen, Spiel- und Abenteuerstände samt Vorgangs- und Speichernachweisen sowie Constraints, Trigger, Funktionen, Rechte und RLS.
- Das private Migrationsprotokoll, den Git-Commit bzw. Release-Tag, PostgreSQL-/Supabase-Versionen und die Projektkonfiguration (Registrierung aus, Site URL, öffentliche Browservariablen).

Vor jeder Schema- oder Datenkorrektur neu sichern, zusätzlich regelmäßig nach dem vertretbaren maximalen Datenverlust. Während getrennter Dumps Schreibzugriffe pausieren. Eine Sicherung gilt erst als vorhanden, wenn ihr Restore geprüft ist.

Lokal geprüfter Ablauf mit synthetischen Daten (Dump und Restore in kurzlebige Datenbanken, Vergleich aller Tabellen, Zugriffs- und Idempotenzprüfungen):

```sh
npx --yes supabase@2.117.0 start
node scripts/test-restore.mjs
node scripts/test-restore.mjs --legacy-identities
```

Wiederherstellung in ein verwaltetes Projekt nach der [Supabase-Anleitung für Backup und Restore](https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore):

1. Leeres Ziel vorbereiten, Registrierung und anonyme Anmeldung ausschalten. Auth-UUIDs müssen zu `private.members` und `feedings.created_by` passen.
2. Vollständigen Satz transaktional mit Abbruch bei Fehlern laden; bei vorhandenen Triggern `session_replication_role = replica` verwenden und danach die normale Triggerwirkung prüfen.
3. Schema- und Migrationsstand mit dem gesicherten Commit abgleichen; nur tatsächlich neuere Migrationen anwenden.
4. Zeilenzahlen, genau zwei Mitgliedschaften, RLS, unzugängliche private Tabellen und Versionsschutz prüfen; keine Testeinträge zwischen echte Daten schreiben.
5. Site URL und öffentliche Variablen setzen, passenden Client veröffentlichen, auf beiden Geräten neu anmelden.
6. Die alte Sicherung behalten, bis Daten und Zugang auf beiden Geräten bestätigt sind. Bei Fehlern nicht weiter migrieren oder den Quellbestand löschen, sondern das leere Ziel erneut aus der Sicherung aufbauen.

Nur lokal vorgemerkte, noch nicht bestätigte Speicherungen liegen kontogebunden auf dem jeweiligen Gerät und sind nicht Teil einer Datenbanksicherung.

## Niemals

- Administrative Schlüssel, `service_role`/`sb_secret_…`, Datenbankpasswörter oder die Projektkennung in Vite-Variablen, GitHub-Variablen oder Git.
- Veröffentlichte Migrationen ändern oder Migration 008 wiederholen.
- Produktive Daten exportieren ins Repository, in Logs oder Screenshots.
- Alte Klone, Branches oder Referenzen aus der Zeit vor der Historienbereinigung pushen.
