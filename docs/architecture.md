# Architektur

Statische PWA aus Vite, Vanilla TypeScript und CSS auf GitHub Pages. Der Browser spricht direkt mit Supabase (Auth und PostgREST); es gibt keinen eigenen Server. Die einzige Vertrauensgrenze liegt daher in der Datenbank.

## Zugriffsschutz

- Der veröffentlichte Code und der Publishable-Key sind öffentlich. Lesen und Schreiben erlaubt Row Level Security nur Konten mit Eintrag in `private.members` (höchstens zwei, eine je Rolle; über die Browser-API nicht änderbar). Siehe [supabase/migrations/](../supabase/migrations/).
- Das Schema `private` hat keine Browserrechte. Die Mitgliedschaft, UUID-Nachweise, interne Sicherungen und Speicherquittungen liegen dort. Zugriffe darauf laufen nur über `SECURITY DEFINER`-Funktionen mit leerem Suchpfad und eng begrenzter Aufgabe.
- Vertraute Anzeigenamen und Speichereffekte der Bezugspersonen liefert eine Familien-RPC zur Laufzeit ([src/caregivers.ts](../src/caregivers.ts)). Fällt sie aus, bleibt das Logbuch nutzbar.

## Logbuch

- Alle Ereignisarten liegen aus historischen Gründen in `public.feedings`; gemeinsame Einstellungen und das Profil in `family_settings`. Supabase-Aufrufe kapselt [src/api.ts](../src/api.ts), Validierung und CSV [src/domain.ts](../src/domain.ts).
- Versionsfilter verhindern, dass eine ältere Fassung eine neuere Änderung überschreibt; bei Konflikten werden Serverwerte ausdrücklich übernommen.
- Neue Einträge behalten UUID und Payload bis zur eindeutigen Bestätigung im kontogebundenen `localStorage`. Ein dauerhafter Nachweis aus UUID und Ersteller (Migration 011) verhindert Wiederverwendung nach dem Löschen, sodass eine Wiederholung nie doppelt anlegt oder eine fremde Korrektur überschreibt.
- Kein Service Worker speichert API-Antworten; Lesen und Speichern brauchen Internet. Ungespeicherte Entwürfe bleiben nur auf dem eigenen Gerät.

## Spiele

[src/game/](../src/game/) wird aus dem Footer dynamisch geladen und lässt sich über `GAME_ENABLED` in [src/main.ts](../src/main.ts) abschalten. Spiele nutzen Anmeldung und Familienzulassung, aber keine Logbuchdaten. Spielstände ändern sich nur über RPCs, die Runde, Kauf oder Speicherung transaktional mit Zeilensperre und dauerhafter Vorgangs-ID anwenden; direkte Browser-Schreibrechte auf die Tabellen gibt es nicht. Ausstehende Vorgänge werden lokal kontogebunden vorgemerkt und idempotent wiederholt. Vollständige Client-Snapshots werden nie zurückgeschrieben; unbekannte Formatversionen nie durch einen frischen Stand ersetzt.

## Prüfung

`npm run check` prüft Fachlogik, echte Formularhandler in Happy DOM, TypeScript und Build. [scripts/test-local-supabase.mjs](../scripts/test-local-supabase.mjs) prüft echte API-, RLS- und Constraint-Regeln, [scripts/test-restore.mjs](../scripts/test-restore.mjs) frische Migrationen und vollständigen synthetischen Restore. Betrieb siehe [operations.md](operations.md).
