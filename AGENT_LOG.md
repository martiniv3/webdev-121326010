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

## Следващи записи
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

## 2026-12-12 · Преглед и корекции по упражнения 1–4

- Цел — проверка и попълване на липсващите тестове и доказателства върху съществуващата реализация.
- План за тази сесия — сравнение на HEAD с указанията, възстановяване на официалната MCP проверка, тестове за първия поток, уточняване на архитектурата и сверяване на доклада за публикацията. Първоначалният план за функцията от упражнение 3 и промените по него не са записани в хранилището.
- Преглед на стария diff — импортът `630b59d` включва основната функционалност, замяна на MCP сървъра и премахване на оригиналната самопроверка. Възстановени са оригиналният проверяващ скрипт и входните му съобщения. Допълнителната проектна проверка използва същите съобщения. За лекциите е сверена номерацията с актуалната програма на курса.
- Контролни проверки — оригиналният MCP тест, диалогът с локален MCP клиент и новите HTTP тестове за първия поток. AC-3 бе проверен и чрез временно премахване на правилото за последното свободно място в отделно локално копие. Тестът се провали по очакваната причина.
- Публикуване — проверката отчете 34/34 и публичен `/health` с HTTP 200. Не е установено невярно твърдение за публикуването по време на тази сесия. Старият резултат 33/34 в доклада е актуализиран.
- Остават за проверка — избор на инструмент в реална агентска сесия за Python MCP, измерен rollback в Render и контролиран отказ на текущия CI при покритие под прага.

## 2026-12-12 · Възстановяване и проверка на праговете

- Прегледах `main` и `backup-before-clubevents` за запис на плана и стъпките по упражнение 3. Документирах наличните комити в `docs/FEATURE.md`.
- Пълният локален пакет с 14 теста даде 88% общо Python покритие и 100% за сервизния слой. При избор само на AC-12 резултатите паднаха до 36% и 41%. И двете проверки за праг върнаха код 2.
- В локална репетиция предишната версия се върна за около 0.1 s. Заглавието се възстанови, `/health` върна 200 и четирите демо събития останаха достъпни.
- За агентската сесия и облачните проверки е необходим вход в GitHub Codespaces и Render.

## 2026-12-12 · Експеримент с Copilot Agent в Codespaces

- В изолирано копие на `ba1343a` VS Code стартира Python MCP сървъра с временна SQLite база и откри седем инструмента.
- Зададох в два нови чата един и същ въпрос за лекция 5, без да назовавам инструмент. Между опитите смених само описанието на `find_lecture` и рестартирах сървъра.
- Copilot избра `find_lecture` с номер 5 и в двата чата. И двата инструмента бяха потвърдени еднократно и завършиха с действителен резултат. Възстанових първоначалното описание в изолираното копие.
- Записах наблюденията в `mcp-server/README.md`. За тази проверка няма измерени кредити по сесия.

## 2026-12-12 · Проверка на прага в GitHub Actions

- Създадох отделен тестов клон `course-coverage-demo-20261212-101544`. Първият пуск избра AC-12, който все още беше само в локалния клон, и приключи с нула теста.
- Използвах публикувания AC-1 при повторния опит. `npm run coverage` отчете 45% срещу праг 80% и завърши с код 2. Това се вижда в [изпълнение 48962806144](https://github.com/martiniv3/webdev-121326010/actions/runs/48962806144).
- Възстанових пълния пакет в тестовия клон и [изпълнение 48963112931](https://github.com/martiniv3/webdev-121326010/actions/runs/48963112931) мина. `main` остана на `ba1343a`.

## 2026-12-12 · Измерен rollback в Render

- С разрешение върнах публичната услуга към предишния успешен `4c62ddb`. Render отчете 10.8 s, а `/health` потвърди работещо приложение и връзка с базата.
- Възстанових `ba1343a` за 12.1 s. Отново зададох `After CI Checks Pass` и проверих, че настройката е запазена, точният комит е отново Live и публичният `/health` отговаря успешно.

## 2026-12-12 · Финални доказателства и бележки за защита

- Сверих бележките за защита с успешния GitHub Actions пуск `48964667048` и публичния Render deploy на `0470686`.
- Възстанових отчетите от двата запазени Copilot чата във VS Code. Първият показва 0.3 кредита, а вторият 0.4 кредита. Добавих показаните входни и изходни токени в `USAGE.md`.
- Прегледах 29 комита за формати на тайни. Сверих съвпаденията с конфигурацията за локалната CI база и с фиктивните стойности в интеграционните тестове. Резултатът е описан в `READINESS.md`.
- Авторът потвърди, че отделно е прегледал Git историята лично и е намерил само тестови стойности. Добавих потвърждението му в `READINESS.md`.
