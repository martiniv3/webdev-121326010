# Agent log

One entry per agent session, newest at the bottom. Be honest: what went wrong is the useful part.

<!-- Copy this block for each session:

## YYYY-MM-DD · <short title>
- Goal:
- Delegated:
- Checkpoints:
- Went wrong:
- Changed by hand:

-->


## 2026-10-29 · MCP server implementation
- Goal: Implement an MCP server from scratch without using a framework.
- Delegated: - Implemented and tested the MCP server functionality during development.
- Checkpoints: The server passed all 12 automated checks using `node mcp-server/check.mjs -- npm run --silent mcp`.
- Went wrong: Initially, only initialization and notification handling worked. The tool-related tests failed because the server did not yet implement `tools/list` and `tools/call`.
- Changed by hand: Created and saved server.js, ran the automated checks, and configured the npm start command.


## 2026-10-29 · Gemini CLI original description
- Goal: Test whether Gemini CLI can discover and use the find_lecture tool.
- Delegated: Asked Gemini CLI what lecture 7 covers using the original tool description.
- Checkpoints: Gemini CLI discovered and invoked the MCP tool successfully.
- Went wrong: No significant issues during this session.
- Changed by hand: Ran the Gemini CLI session and recorded the token statistics.


## 2026-10-29 · Gemini CLI modified description
- Goal: Compare tool selection after changing the find_lecture description.
- Delegated: Asked Gemini CLI the same question after modifying the tool description.
- Checkpoints: Observed the model's tool selection and recorded the token statistics.
- Went wrong: No significant issues.
- Changed by hand: Modified the tool description, ran the second session, and recorded the results.


## 2026-11-13 · Exercise 2 — Club Events Slice 1 implementation

- Goal: Plan and implement Slice 1 of the Club Events project according to SPEC.md.
- Delegated: Used GitHub Copilot Student to review the project instructions, prepare an implementation plan and implement the sign-in and upcoming events functionality.
- Checkpoints: Copilot completed the implementation. Automated tests passed (3/3). Manual verification confirmed AC-9, AC-10 and AC-11. The Exercise 2 structural checks passed (32/32).
- Went wrong: The seeded test account initially had a password hash that did not authenticate with the intended test password. A new bcrypt hash was generated and verified, after which sign-in worked. The root URL `/` also displayed `Cannot GET /`; this was outside the Slice 1 acceptance criteria.
- Changed by hand: Corrected the seeded test account password hash in migration `003_set_seed_password.sql`, performed the manual acceptance checks and documented the Slice 1 results in SPEC.md.
- Additional verification: The initial automated test run failed on AC-10 because the test used an outdated password (`password`) instead of the actual seeded account password. Updated the test credentials to match the seeded account. All three automated tests subsequently passed (3/3).

# Python implementation phase

# Agent log

## 2026-11-24 · Начална реализация и локални проверки
- Goal: работеща референтна реализация на ClubEvents по публикуваното задание.
- Delegated: генериране на код, SQL миграции, интерфейс, тестове, конфигурация за CI и чернови на документи чрез ChatGPT.
- Checkpoints: преглед на осемте страници; Python и JavaScript syntax; изпълнение на интеграционните тестове и coverage; опит за браузърен тест.
- Went wrong: Chromium отговори ERR_BLOCKED_BY_ADMINISTRATOR за локалния адрес; визуални проверки не са отчетени като успешни. Няма достъп до PostgreSQL/Docker/външни ключове в текущата среда.
- Changed by agent: SQL е отделен в Repository; публична непотвърдена регистрация е изключена; добавен е реален race test с отделни DB обекти.
- Changed by hand: няма документирана ръчна промяна от студента в тази сесия.

## Следващи записи (попълва студентът след реална работа)
Дата, Goal, Delegated, Checkpoints, Went wrong, Changed by hand. Добавяй отделен запис за всяка сесия и не представяй черновата като собствена проверка.

## 2026-11-29 · Testing, deployment and external integrations

- Goal: Transfer the tested ClubEvents implementation
  to the official course repository and deploy it.

- Delegated: ChatGPT assisted with debugging, test
  interpretation, deployment instructions, configuration
  and documentation.

- Checkpoints:
  - All 11 automated backend tests passed.
  - Python coverage reached 88%.
  - Service layer branch coverage reached 100%.
  - JavaScript character coverage reached 86.3%.
  - Browser tests passed at 380, 768 and 1280 pixels.
  - All 11 acceptance criteria traced to tests.
  - Exercise 2: 32/32 checks passed.
  - Exercise 3: 18/18 checks passed.
  - Exercise 4: 33/34 checks passed.
  - Neon PostgreSQL migrations succeeded.
  - Render deployment succeeded.
  - Google OAuth sign-in succeeded.
  - The Google user was stored in Neon.
  - Organizer permissions were configured.
  - Real Gemini API event generation succeeded.
  - An event was created and verified in Neon.
  - Local MCP protocol tests passed.

- Went wrong:
  - CSRF origin validation initially failed in Codespaces.
  - Chromium initially lacked system dependencies.
  - A form element named reset shadowed form.reset().
  - The first Render deployment failed because the
    production configuration was incomplete.
  - These issues were resolved.

- Changed by hand:
  - Executed Git transfer and verification commands.
  - Ran the automated and browser tests.
  - Configured Neon, Render, Google OAuth and Gemini API.
  - Assigned organizer permissions through Neon.
  - Tested the public application and created an event.
  - Verified the stored data in Neon.

- Remaining limitations:
  - Additional Gemini CLI sessions were skipped.
  - The new MCP integration with a real CLI client
    was not verified.
  - Some manual UI checks remain incomplete.
  - Peer review remains incomplete.
  - Exact ChatGPT session token statistics are unavailable.
