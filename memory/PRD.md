# PRD – Krypto Trader (extern deployt auf Render, Repo: dean06greif-ai/Krypto_Trader, Basis Branch main13.8)

## Analyse-Session ML-Ausbau (13.06.2026)
Repo main13.8 geklont, in /app eingerichtet und lauffähig gemacht (Backend+Frontend laufen, Live-Marktdaten via Bitunix; keine LLM-/Bitunix-Keys gesetzt → KI Trader idle). Nur Analyse durchgeführt (kein Code geändert). Kernbefunde für den geplanten ML-Neuaufbau:
- ML (ai_ml_lab.py) beeinflusst keine Trade-Entscheidung: predict_* nur in UI-Endpoint + Prompt-Text (Placebo bestätigt); kein ML-Gate in _emit_signal.
- Trainingsmethodik: geshuffelte StratifiedKFold-CV auf Zeitreihen (Leakage), kein Holdout/Walk-Forward, Optuna-Selektions-Bias, MIN_SAMPLES=40 zu klein, Modell wird ohne Versionierung überschrieben.
- Snapshot-Prune MAX_SNAPSHOTS=20000 → bei 22 Symbolen × 15min nur ~10 Tage effektive Feature-Historie (lookback_days=120 wirkungslos); nearest_snapshot-Fallback trainiert still auf Platzhaltern.
- Label-Kette brüchig: 3 Ergebnis-Wahrheiten (signals.result TP1-Touch / auto_trades.realized_pnl / ai_decisions.outcome), Signal-Evaluation nur für heutigen Tag (Swing bleibt unlabeled), Fees verzerren Breakeven zu loss.
- Zwei Regime-Definitionen: regime_engine v2 (stark, ungenutzt vom KI Trader) vs. Observer-Heuristik; Regime-Zuordnung an Rewards zum Close- statt Entry-Zeitpunkt; Regime kein ML-Feature.
- Selektions-Bias: nur emittierte konfidenz-gefilterte Trades gelernt; ai_ghost_trades + ai_rewards ungenutzt fürs ML; Features zirkulär (confidence, sl/tp).
- Candle-Welten getrennt: Live-Features aus 4h-1m-Puffer; numpy-Disk-Historie (candle_cache) ML-seitig unangebunden; Cache in /tmp (Render-flüchtig).
- ai_decisions ohne Index; ai_engine.py 3171-Zeilen-Gott-Objekt; ML-UI ohne echte Grafiken (keine Kalibrierung/Equity/Lernkurve).
- Stärken als Basis: Ghost→Paper→Live-Gating (Strategie-Labor), Optimizer mit Walk-Forward/Robustheit, Regime-Engine v2, reiche Trade-Dokumente, 115 Testdateien.

Nächster Schritt: User teilt seine Gedanken → dann gemeinsamer Plan für ML-Neuaufbau (robust, langfristig profitabel, echte Grafiken, kein Placebo).

## ML-Umbau gestartet (13.08.2026)
Briefing final erhalten (Hybrid: LLM entscheidet, ML predictet/gated nach Eskalationsstufen; Beehive bleibt).
Fortschritt, Phase-0-Reihenfolge und alle offenen User-Entscheidungen leben ab jetzt in
/app/memory/ML_REBUILD_STATUS.md (maßgebliche Handover-Datei, nach jedem Schritt aktualisiert).
Erledigt: 0.1 Snapshot-Prune zeitbasiert (200 Tage statt 20k-Cap/~10 Tage) + ts-Index, getestet.
Update (später am 13.08.): Prod-.env erhalten → LLM-Keys aktiv (5 Provider), PROD_MONGO_URL nur-lesend
(Bitunix/Telegram/Supabase bewusst NICHT übernommen). Echte Zahlen: 167 Trades (28 KI), 35.993 Decisions
(304 mit Outcome), 622 gelabelte Signale, ai_rewards leer. Fixes 0.2 (entry_market_snapshot an Trade +
Decision) und 0.3 (Swing-Labeling 14-Tage-Fenster, kein Midnight-Reset) umgesetzt; Testing-Agent grün
(Report /app/test_reports/iteration_13.json). Details in ML_REBUILD_STATUS.md.

## 2. Handover (13.08.2026, neuer Agent)
Repo frisch geklont + eingerichtet, User-.env erneut selektiv übernommen (LLM-Keys, Admin,
PROD_MONGO_URL nur-lesend; Bitunix/Telegram/Supabase bewusst NICHT). User-Entscheidungen erhalten:
0.1–0.3 bereits auf Render deployt, keine Persistent Disk, Mongo Gratis-Tier, Gate vor Sizer,
Krypto-only für ML v1. Fix 0.4 umgesetzt (prompt_version an jede ai_decision:
master_prompt.version_hash() + ANALYSIS_PROMPT_HASHES, Details in ML_REBUILD_STATUS.md).

## Original-Problemstellung
Bestehende, produktiv laufende Daytrading-Website (FastAPI + React + MongoDB, extern auf Render deployt – Originalstruktur MUSS erhalten bleiben). Verbesserungen sauber, modular, rückwärtskompatibel in die bestehende Architektur einpflegen:
1. Rate-Limit-Fehlermeldungen zusammenfassen (kein Riesen-Text), aber weiterhin genau zeigen welches Modell bei welchem Assistenten betroffen war.
2. Weitere Backup-API-Keys: Cerebras x2, Mistral x1, OpenRouter x1 – als Backup INNERHALB des bestehenden Modells (wie bisherige _BACKUP-Keys).
3. KI-Trader auf mehrere vielseitige Daytrading-Strategien anlernen (Setups selbst suchen, Strategien bewerten, verbessern/verwerfen, KI-Gedächtnis, inkl. Swing, Hedge; nicht stur immer dasselbe TP-Muster). ML-Training existiert bereits (services/ai_ml_lab.py, sklearn+optuna).
4. Token-Verbrauch der Prompts beachten (sparsam).
5. Schlechte Trades fixen – Beobachtung des Users: immer gleiche Richtung, mehrere Trades in derselben Preiszone.

## Architektur (unverändert, Render-kompatibel)
- backend/ FastAPI (server.py als App-Assembly, routers/, services/, core/), MongoDB via MONGO_URL
- frontend/ React (craco), REACT_APP_BACKEND_URL
- Alle API-Routen mit /api-Präfix

## Implementiert (12.06.2026)
1. **Zusammengefasste KI-Ausfall-Meldungen** (`services/notifications.py`):
   - `_fail_lines`: gruppiert nach Provider+Ursache statt einer Zeile pro Modell, Modelle bleiben einzeln benannt.
   - `notify_model_failure`: sammelt Ausfälle 75s (`MODEL_FAILURE_AGGREGATE_S`) und sendet EINE Glocken-Meldung; `summarize_model_failures()` (rein, testbar) formatiert: "• groq – Rate-Limit erreicht → Analyst: modelA, modelB · Trade-Manager: modelC". Dedupe/Cooldown 15 min pro Provider+Ursache.
2. **Mehrfach-Backup-Keys** (`services/ai_providers.py`): `provider_keys()` liest `<ENV>`, `<ENV>_BACKUP`, `<ENV>_BACKUP2` … `_BACKUP9` in Prio-Reihenfolge; neue `backup_key_counts()`. `backup_keys_info()` bleibt bool (UI-kompatibel).
   - **Render-ENV neu setzen:** CEREBRAS_API_KEY_BACKUP2=csk-kkyk…, CEREBRAS_API_KEY_BACKUP3=csk-ep59…, MISTRAL_API_KEY_BACKUP=rS5GC…, OPENROUTER_API_KEY_BACKUP2=sk-or-v1-d7fa…
3. **Strategie-Playbook** (`services/ai_playbook.py`, neu): 10 Setups (trend_follow, breakout, squeeze_breakout, mean_reversion, range_fade, liquidity_sweep, momentum_news, pullback, swing_trend, hedge) mit kompakten Beschreibungen (tokensparend). Performance-Tracking pro Setup aus ECHTEN geschlossenen KI-Trades (30 Tage, auto_trades.setup), Urteile bewährt/neutral/test/schwach, automatisches SPERREN schwacher Setups (technisch erzwungen in _emit_signal) + Re-Test nach 14 Tagen. Prompt-Block via `_analysis_extra_blocks` (nur Analyse, nicht Review). Decision-Schema um Pflichtfeld "setup" erweitert (beide Prompts, inkl. Regel: SL/TP passend zum Setup statt Standardwerte). Setup wird am Trade gespeichert (`bitunix_trade.py`) und in der Offene-Trades-Übersicht der KI angezeigt. Neuer Endpoint `GET /api/ai/playbook`.
4. **Diversifikations-Guards gegen schlechte Trades** (`ai_playbook.diversification_check`, erzwungen in `ai_engine._diversification_gate` → `_emit_signal`):
   - Richtungs-Guard: max. N gleichzeitig offene KI-Trades in DIESELBE Richtung (config `max_same_direction`, Default 3, 0=aus, Clamp 0..20). Hedges (Gegenrichtung) nie blockiert.
   - Cluster-Guard: Mindestabstand zwischen Entries auf demselben Symbol+Richtung (config `min_entry_distance_pct`, Default 0.5 %, Clamp 0..5).
   - UI-Controls im AITradingPanel-Setup: data-testid `ai-max-same-direction-select`, `ai-min-entry-distance-input`.
5. **Tests**: `tests/test_playbook_backups_notify.py` (12 Tests, grün). Gesamt-Unitsuite: 546 passed; 9 Fehlschläge existieren identisch im unveränderten Original-Repo (pre-existing: test_regime_engine, test_ai_lab, test_ai_team_regression, test_iter_ai_supervisor_auto).

## Testergebnis (Testing-Agent Iteration 11)
Backend 100 %, Frontend 100 %, keine Issues. Config-Persistenz + Clamps verifiziert, UI-Controls end-to-end, Frontend-Regression sauber.

## User Personas
- Admin/Owner (einziger Nutzer): steuert KI-Trader, Paper-/Live-Trading via Bitunix, Telegram-Benachrichtigungen.

## Backlog / Nächste Aufgaben
- P1: Setup als Feature ins ML-Lab (ai_ml_lab FEATURES) aufnehmen, damit das ML-Modell pro Setup lernt.
- P1: Playbook-Statistik im Frontend visualisieren (eigene Karte im KI-Panel, nutzt GET /api/ai/playbook).
- P2: backup_key_counts im /api/ai/status + UI-Anzeige der Anzahl Backups pro Provider.
- P2: Debounce (200–300 ms) für die Config-Autosaves im AITradingPanel.
- P2: Korrelations-Guard (BTC/ETH/SOL als ein Richtungs-Risiko zählen).

## Wichtige Hinweise
- Lokale Preview-.env: lokale Mongo (mongodb://localhost:27017), ADMIN_PASSWORD=KryptoAdmin!2026 (nur Preview; Render behält eigene ENV). Bitunix/Telegram/Gemini-Keys lokal absichtlich leer.
- Pre-existierende 9 Testfehlschläge NICHT als Regression werten.
