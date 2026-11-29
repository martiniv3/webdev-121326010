# Readiness report: ClubEvents

## 1. Live URL and how to verify it
Приложението е публикувано в Render:
https://clubevents-121326010.onrender.com

Как проверих: публичният /health връща HTTP 200.
Входът с Google работи успешно.
Потребителят и създаденото събитие са проверени
в онлайн PostgreSQL базата Neon.
Официалната проверка ex4 премина 33/34.

## 2. Environment variables
| Name | Purpose | Source | Secret |
|---|---|---|---|
| APP_ENV | production/development | конфигурация | не |
| PORT | HTTP port | Render/local | не |
| BASE_URL | точен HTTPS origin/redirect | Render | не |
| DATABASE_URL | PostgreSQL връзка | Neon | да |
| GOOGLE_CLIENT_ID | OAuth ID | Google Cloud | не |
| GOOGLE_CLIENT_SECRET | OAuth secret | Google Cloud | да |
| GEMINI_API_KEY | AI access | Google AI Studio | да |
| GEMINI_MODEL | избран модел | Google API | не |
| MCP_SESSION_TOKEN | нормална сесия | локален CLI | да |

Сесийните токени са непрозрачни случайни стойности с хеш в БД; SESSION_SECRET за подписване не е нужен, защото бисквитката не носи подписани данни.

## 3. What happens when things fail
- Локално симулирана недостъпна БД: /health → 503, API → 500 с общо съобщение, без stack trace. Проверено от AC-10.
- Невалидни данни: 422; конфликт: 409. Проверено AC-3/5.
- Лош deploy и rollback: неизпробван. Render → Deploys → избери последен работещ deploy → rollback; измери време, провери /health и данните. Не връщай разрушителна миграция без план.

## 4. Four states of one screen
Събития: при заявка се вижда „Зареждане“, при липса на резултати — празно съобщение, при 4xx/5xx — четима грешка и retry, при успех — карти и статус. Браузърните тестове преминаха успешно на 29.11.2026 в официалния Codespace. Проверени са празни резултати, успешни операции, симулирана грешка и повторен опит. Loading състоянието предстои да се провери отделно.

## 5. Request waterfall
Очакван път: HTML → CSS/JS → /api/me → /api/events; organizer заявява clubs и own events паралелно. Това е анализ на кода, не измерен waterfall. Изпълни Network → Disable cache → Reload на live URL; приложи screenshot и действителни времена. npm run test:ui също отпечатва локални resource timings.

## 6. Security basics checked
- Локалните API тестове проверяват 401, 403, CSRF origin/custom header, expiry, собственост, капацитет. SQL параметризиран; DOM textContent; CSP.
- Cookies HttpOnly (не се четат от JS), SameSite=Lax (ограничава cross-site), Secure в production (само HTTPS), Max-Age 86400. OAuth state еднократен.
- Примерни демо пароли са само за локални .test акаунти и не се seed-ват в production. Няма въведени действителни ключове.
- Публичният HTTPS адрес е проверен успешно. Пълният одит на Git history остава отделна проверка. Изпълни `git log -p --all`, `git status --ignored` и course checks след качване. Не публикувай .env.

## 7. Known gaps, ranked by risk
1. Публичното разгръщане, Neon и OAuth работят. Постоянството на данните след повторен deploy и CI gating трябва да се документират отделно.
2. Реалното AI генериране работи. Отказът на доставчика е тестван локално чрез симулация.
3. Автоматизираните браузърни проверки са успешни. Остават пълна клавиатурна навигация, 200% zoom, ръчен преглед на контраста и DevTools waterfall.
4. Peer review не е направена; обмен на repo и регресионни commits след истинска рецензия.
5. Rate limiter е in-memory, за един процес; Python http.server е учебна реализация, не hardened production stack. При растеж – WSGI/ASGI сървър, shared rate limit, мониторинг. Довереният оператор отговаря за проверка на локалните имейли.

## 8. Model feature
Gemini 2.5 Flash. Само доброволно въведена идея + инструкции се изпращат. Официален ценоразпис проверен на 24.11.2026: https://ai.google.dev/gemini-api/docs/pricing/ — $0.30/1M input text и $2.50/1M output (вкл. thinking). Примерна сметка за 300 input + 200 output: 300×0.30/1 000 000 + 200×2.50/1 000 000 = $0.00059. Това е оценка, не измерено извикване. При промяна на модел/цена преизчисли. AC-8 проверява липса на ключ, грешен отговор и fake success. Реалното генериране чрез Gemini API е успешно проверено в публичното приложение.


### Provider down / fallback

При липсващ API ключ, timeout, недостъпен Gemini,
HTTP 429 или невалиден JSON отговор приложението
използва локален резервен вариант (fallback).

Потребителят получава заглавие, кратко описание
и етикет, генерирани локално от въведената идея.
Интерфейсът ясно обозначава резервния вариант.
Нищо не се записва без ръчно потвърждение.

Timeout на заявката: 8 секунди.

Как проверих: AC-8 и npm run test:ui.
Симулираният отказ и успешният модел преминаха
проверките на 29.11.2026. Реална заявка към Gemini е успешно проверена на 29.11.2026.

## 9. MCP
Локален stdio server с пет проектни инструмента и два учебни. Токенът се проверява от нормалната Services.session при всяко извикване. Няма администраторски права или публичен MCP endpoint; не е необходимо да се излага на интернет. HTTP и MCP използват общ бизнес слой. AC-9 проверява протокол и права. Интеграцията на новия Python MCP сървър с реален Gemini CLI клиент не е проверена.


### MCP permissions – кой може да извиква инструментите

Учебните инструменти find_lecture и list_lectures
са достъпни без потребителска сесия.

Проектните инструменти изискват валиден
MCP_SESSION_TOKEN. Сървърът проверява сесията
в базата данни при всяко извикване.

Удостовереният потребител може:
- Да разглежда предстоящите събития.
- Да вижда собствените си записвания.
- Да се записва при налични свободни места.
- Да отменя само собствените си записвания.

Само организатор може да използва draft_event.

Невалидна, изтекла или липсваща сесия не дава
достъп до проектните инструменти.

MCP използва същия service layer като REST API.

Как проверих: AC-9 и node mcp-server/check-local.mjs.
Локалният протокол премина успешно 8 JSON-RPC
проверки на 29.11.2026. Допълнителните Gemini CLI сесии са пропуснати.

## 10. How I checked – доказателства

Дата: 29.11.2026.
Среда: GitHub Codespaces, webdev-121326010.

| Проверка | Метод | Резултат |
|---|---|---|
| Сървърна логика | npm test | 11/11 |
| Python coverage | npm run coverage | 88% |
| Service layer | Branch coverage | 100% |
| JavaScript | npm run test:ui | 86.3% character coverage |
| Traceability | npm run traceability | AC-1 до AC-11 |
| Адаптивност | Playwright 380/768/1280 px | 4 екрана |
| Избрани цветови комбинации | Playwright | 6.86:1 минимум |
| Локално зареждане | Browser Performance API | 63 ms |
| MCP протокол | check-local.mjs | PASS |
| Упражнение 2 | checks/ex2.mjs | 32/32 |
| Упражнение 3 | checks/ex3.mjs | 18/18 |

Снимки на интерфейса: docs/screenshots/.
Измерванията са локални, не от публичен deploy.
Google OAuth, Gemini API, Neon и Render са успешно проверени в публичното приложение.


## 11. Production verification - 29.11.2026

| Component | Result | Evidence |
|---|---|---|
| Render | PASS | Public application loads |
| HTTPS | PASS | Official exercise 4 check |
| Health endpoint | PASS | HTTP 200 |
| Neon PostgreSQL | PASS | Tables and stored records verified |
| Google OAuth | PASS | Successful Google sign-in |
| Organizer permissions | PASS | Organizer panel accessible |
| Gemini API | PASS | Real AI-generated event proposal |
| Event creation | PASS | Event visible in Neon |

The initial deployment failed because the required
production configuration was incomplete. Adding the
correct BASE_URL and Google OAuth credentials resolved
the startup failure.

The actual Gemini model is controlled by GEMINI_MODEL
in Render. The earlier pricing calculation is a
historical estimate for Gemini 2.5 Flash, not a
measurement of the production request.

Remaining manual checks are recorded in docs/UI.md.

## 12. Final verification - 29.11.2026

### Continuous integration

GitHub Actions workflow: 46276279126.
Result: SUCCESS.
Test job duration: 1 minute 20 seconds.

All workflow steps passed:
- PostgreSQL container initialization.
- SQLite and PostgreSQL-configured test runs.
- Coverage thresholds.
- Acceptance criteria traceability.
- Playwright browser tests.
- Docker build.

The original CI failure was caused by incorrect
quoting of the PostgreSQL health-check command.
The configuration was corrected and tested.

### Continuous deployment

Render automatically deployed the application
after successful CI checks.

Data persistence was verified after redeployment:
the previously created event remained available
in Neon PostgreSQL.

### Manual UI verification

- Keyboard navigation: PASS.
- Visual contrast review: PASS.
- Network waterfall: PASS.
- Loading, empty, error and success states: PASS.
- 200% zoom and mobile view: PASS.

Evidence: docs/UI.md and docs/screenshots/.

### Remaining limitations

- The new Python MCP server was not tested
  with a real Gemini CLI client.
- Additional agent sessions were skipped.
- Peer review and review-driven regression
  commits remain incomplete.
- GitHub Actions reports a non-blocking
  Node.js 20 deprecation warning.
