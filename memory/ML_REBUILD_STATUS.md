# ML Rebuild Status

## Aktueller Stand (Datum: 2026-08-13)
- Aktive Phase: Phase 0 (Fixes vor jedem ML-Training)
- Aktueller Schritt: 0.1 Snapshot-Prune zeitbasiert
- % geschafft grob: 5%

## Kontext (einmal lesen, dann Abschnitte unten)
Briefing des Users: Hybrid-Architektur (LLM bleibt Entscheider, ML predictet parallel
Erfolgswahrscheinlichkeit; Eskalation Shadow → Sizer → Gate, jede Stufe nur mit expliziter
User-Freigabe; Haupt-Agent hat Gate-vor-Sizer empfohlen, User-Entscheidung offen).
Beehive (Multi-LLM-Rollen) bleibt, Modell wird als Feature geloggt. Scope: alle 22 Instrumente
(Haupt-Agent empfiehlt Krypto-only für Modell v1, User-Entscheidung offen).
Phase-0-Reihenfolge (vom Haupt-Agent umsortiert, vom User-Briefing abweichend begründet:
irreversibler Datenverlust zuerst):
  0.1 Snapshot-Prune zeitbasiert (stoppt Datenvernichtung)
  0.2 entry_market_snapshot am Trade + an der Decision im Entry-Moment
  0.3 Swing-Labeling DB-basiert (statt RAM open_signal_evals + Midnight-Reset)
  0.4 prompt_version + LLM-Modell an jede Entscheidung binden
  0.5 Ergebnis-Wahrheit vereinheitlichen (kanonisch: Vorzeichen realized_pnl inkl. Fees) + Migration
  0.6 /tmp-Candle-Cache → persistenter Pfad (Render; blockiert auf User-Info zu Persistent Disk)
  0.7 Regime-Brücke Welt A (Observer-Heuristik) → Welt B (regime_engine v2): erst Kosten-Nutzen-Analyse
  0.8 Beehive: keine Modell-Änderung nötig (Analyse 2026-08-13: alle Rollen Free-Tier, Presets gut);
      Rest = UI-Kosten-Panel (Backend existiert: ai_token_usage + GET /api/ai/token-usage)
Danach: Anti-Overfitting-Pipeline (Purged WF + Embargo, Permutationstests, Monte-Carlo/GBM,
Kalibrierung), Meta-Labeler (XGBoost/LightGBM), UI (Kalibrierungs-Chart = Placebo-Detektor,
Hybrid-Scoreboard, Robustheits-Dashboard, SHAP pro Trade).
Stopp-Metrik fürs Tuning: Brier-Score + ökonomischer Uplift (nicht Kalibrierung allein).
Verbote: Paper/Live/Backtest-Trades mischen, geshuffelte CV, Look-Ahead, Deep Learning <10k Trades.

## Erledigt
- [0.1] Snapshot-Prune zeitbasiert — 2026-08-13 — `services/ai_market_observer.py`:
  Anzahl-Cap (20k, ≈10 Tage Fenster) ersetzt durch SNAPSHOT_RETENTION_DAYS=200 (zeitbasiert)
  + Notbremse MAX_SNAPSHOTS=500k; `core/indexes.py`: neuer Index `snapshots_ts` (ts aufsteigend),
  damit der Prune keinen Collection-Scan macht — getestet: Skript-Test gegen lokale Mongo
  (alte/neue Docs eingefügt, Prune löscht nur >200 Tage; Notbremse geprüft) + Backend-Neustart sauber.
  Hinweis: finaler Retention-Wert hängt an User-Antwort zum Mongo-Tier (200d ≈ 140–160 MB bei 22 Symbolen).

## In Arbeit
- (nichts)

## Als Nächstes
- [0.2] entry_market_snapshot am Trade + Decision — Einbaupunkte: `bitunix_trade.on_signal`/Trade-Doc-Erstellung
  (Z. ~1090-1170) und `ai_engine._emit_signal` (Decision-Doc); Quelle: `market_observer.features_for(symbol)`
  bzw. `compute_features(scanner.candle_buffer[symbol])`. Warum jetzt: jeder Trade ohne Entry-Kontext
  ist für ML für immer verloren.

## Noch nicht getestet (Testing-Backlog)
- (leer)

## Offene Entscheidungen des Users
- Render-MongoDB-Zugang oder Export (auto_trades, signals, ai_decisions, ai_token_usage) — blockiert
  echte Trade-Zahl, Migrationsplanung (0.5) und Beehive-Kosten-Verifikation
- MongoDB-Tier (M0/M2/M5/eigener Server) — blockiert finalen Snapshot-Retention-Wert
- Render Persistent Disk vorhanden? — blockiert 0.6
- Gate vor Sizer (Empfehlung Haupt-Agent) oder Sizer vor Gate (Briefing)? — blockiert Phasen-Design B/C
- Krypto-only für Modell v1 (Empfehlung, wegen Yahoo-Synthetik-Volumen bei Gold/Öl/Forex) oder alle 22?
- LLM-API-Keys (Groq/Gemini/OpenRouter/Cerebras) für Live-Beobachtung in dieser Umgebung

## Bekannte Baustellen / Tech-Debt
- 3 Ergebnis-Wahrheiten (signals.result TP1-Touch / auto_trades.realized_pnl / ai_decisions.outcome) — P0 (=0.5)
- Swing-Signale bleiben unlabeled (RAM + Midnight-Reset, core/state.py Z.25, core/scheduler.py Z.163) — P0 (=0.3)
- ML-Labor: geshuffelte StratifiedKFold auf Zeitreihen, MIN_SAMPLES=40, kein Holdout, Platzhalter-Features,
  Modell ohne Versionierung überschrieben (`services/ai_ml_lab.py`) — P0, wird durch Neubau ersetzt
- Zwei Regime-Welten ohne Brücke (Observer classify_regime vs. regime_engine v2) — P1 (=0.7)
- Regime an Rewards zum Close- statt Entry-Zeitpunkt (`ai_rewards._regime_for`) — P1, löst sich mit 0.2
- ai_decisions ohne Index (ts, signal_id) — P2, beim nächsten indexes.py-Anfassen mitnehmen
- ai_engine.py 3171-Zeilen-Gott-Objekt — P2, nur bei Gelegenheit entflechten, kein Selbstzweck

## Handover-Notiz
Falls du der neue Agent bist: Lies zuerst diese Datei, dann /app/memory/PRD.md, dann /app/README.md.
Der letzte Schritt war 0.1 (Snapshot-Prune zeitbasiert, getestet). Der nächste geplante Schritt ist 0.2
(entry_market_snapshot am Trade + Decision im Entry-Moment).
Es gibt keine offenen ungetesteten Änderungen.
Wichtig: Diese Umgebung hat eine FRISCHE lokale MongoDB — die echten Produktionsdaten des Users liegen
in der Render-MongoDB (Zugang noch ausstehend, siehe Offene Entscheidungen). Ohne LLM-Keys ist der
KI Trader hier im Leerlauf; Marktdaten (Bitunix public) laufen.
