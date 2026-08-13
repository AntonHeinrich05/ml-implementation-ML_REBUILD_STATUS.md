#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================
user_problem_statement: >
  Laufender ML-Umbau (Phase 0) einer produktiven Daytrading-Website (Render).
  Fix 0.4: prompt_version (Inhalts-Hash MasterPrompt + Hash Analyse-Systemprompt)
  an jede ai_decision binden, damit ML-Daten nach Prompt-Stand segmentierbar sind.

backend:
  - task: "Fix 0.4: prompt_version an jeder ai_decision"
    implemented: true
    working: true
    file: "backend/services/ai_engine.py, backend/services/ai_master_prompt.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
      - working: "NA"
        agent: "main"
        comment: >
          MasterPromptStore.version_hash() (sha256 ueber text+lesson_policy+rules, 10 Zeichen,
          revert-sicher) neu; ai_engine: ANALYSIS_PROMPT_HASHES (lean/full) + prompt_version_info();
          run_analysis schreibt prompt_version-Dict (analysis, variant, master, master_v, combined)
          in jedes Decision-Doc. Isolierter Test /app/tests/test_fix_0_4_prompt_version.py: 3 PASS
          (Hash-Determinismus+Revert, Struktur lean/full, Integration via run_analysis mit gemocktem
          LLM gegen lokale Mongo). Regression: pytest -k "master_prompt or prompt" 49 passed;
          test_ai_team_api/regression 5 Fails identisch mit unveraendertem Stand (git stash
          verifiziert, pre-existing/umgebungsbedingt). Backend-Neustart sauber, /api/ai/status 200.
      - working: true
        agent: "testing"
        comment: >
          ALLE TESTS BESTANDEN. Unit-Tests: (1) version_hash deterministisch, 10 Zeichen, 
          aendert sich bei Text-/Rules-Aenderung, Revert liefert Original-Hash (Hash: 54f7aa0082). 
          (2) prompt_version_info("lean") vs ("full"): unterschiedliche analysis-Hashes 
          (lean: 04096d537b, full unterschiedlich), korrektes combined-Format 
          (lean-04096d537b+54f7aa0082), master == master_prompt.version_hash(), 
          master_v == master_prompt.version (10). (3) Integration: run_analysis mit gemocktem 
          LLM schreibt ai_decision-Doc mit korrektem prompt_version-Feld (variant, analysis, 
          master, master_v, combined) in lokale Mongo. Regression-Tests: /api/ai/status 
          liefert 200 mit plausiblem JSON (enabled: false, provider: gemini, model: 
          gemini-3.5-flash). /api/ai/master-prompt (GET) liefert 200 mit vollstaendigem 
          MasterPrompt (version: 10, text, rules, lesson_policy). Keine Fehler in Backend-Logs. 
          Fix 0.4 funktioniert korrekt und vollstaendig.

frontend: []

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 14

test_plan:
  current_focus:
    - "Fix 0.4: prompt_version an jeder ai_decision"
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
  - agent: "main"
    message: >
      Bitte NUR Fix 0.4 testen (Backend). Kern: services/ai_master_prompt.py version_hash(),
      services/ai_engine.py prompt_version_info() + Wiring in run_analysis (~Z.1695).
      WICHTIG: KI Trader NICHT aktivieren, keine echten LLM-Analyse-Laeufe noetig -
      Integrationspruefung wie in /app/tests/test_fix_0_4_prompt_version.py (LLM mocken).
      PROD_MONGO_URL in backend/.env ist NUR-LESEND (nie schreiben!), Dev-DB = lokale MONGO_URL.
      Login-Daten in /app/memory/test_credentials.md. Pre-existing Test-Fails in
      test_ai_team_api/test_ai_team_regression/test_regime_engine NICHT als Regression werten.
  - agent: "testing"
    message: >
      Fix 0.4 vollstaendig getestet und BESTANDEN. Alle Unit-Tests (version_hash, 
      prompt_version_info, Integration mit gemocktem LLM) laufen gruen. Regression-Tests 
      (/api/ai/status, /api/ai/master-prompt) funktionieren korrekt. Keine Fehler gefunden. 
      Implementation ist korrekt: MasterPromptStore.version_hash() generiert inhaltsbasierten 
      10-Zeichen-Hash (revert-sicher), prompt_version_info() liefert korrektes Dict mit 
      analysis/variant/master/master_v/combined, run_analysis schreibt prompt_version an 
      jede ai_decision (Zeile 1740 in ai_engine.py). Backend laeuft stabil, keine Logs-Fehler. 
      Task kann als erfolgreich abgeschlossen markiert werden.
