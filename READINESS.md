# Readiness report: ClubEvents

## 1. Live URL and how to verify it
Не е разгърнато. course.json liveUrl е празен. След Render/Neon setup впиши реалния HTTPS адрес, отвори /health, влез с предоставен тестов акаунт, запиши се и презареди. Локално /health е проверен чрез HTTP тест. Публичният адрес остава задължителен.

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
Събития: при заявка се вижда „Зареждане“, при липса на резултати — празно съобщение, при 4xx/5xx — четима грешка и retry, при успех — карти и статус. Кодът е прегледан; браузърният сценарий още не е изпълнен успешно поради локална политика.

## 5. Request waterfall
Очакван път: HTML → CSS/JS → /api/me → /api/events; organizer заявява clubs и own events паралелно. Това е анализ на кода, не измерен waterfall. Изпълни Network → Disable cache → Reload на live URL; приложи screenshot и действителни времена. npm run test:ui също отпечатва локални resource timings.

## 6. Security basics checked
- Локалните API тестове проверяват 401, 403, CSRF origin/custom header, expiry, собственост, капацитет. SQL параметризиран; DOM textContent; CSP.
- Cookies HttpOnly (не се четат от JS), SameSite=Lax (ограничава cross-site), Secure в production (само HTTPS), Max-Age 86400. OAuth state еднократен.
- Примерни демо пароли са само за локални .test акаунти и не се seed-ват в production. Няма въведени действителни ключове.
- Git history и публичен HTTPS не са проверени, защото няма студентско repo/deploy. Изпълни `git log -p --all`, `git status --ignored` и course checks след качване. Не публикувай .env.

## 7. Known gaps, ranked by risk
1. Не е проверено публично разгръщане, Neon persistence и OAuth. Изпълни deployment и CI.
2. Реално AI извикване не е проверено; избери наличен модел и ключ, пробвай и без ключ.
3. Браузърни размери/клавиатура/контраст и waterfall не са потвърдени тук; изпълни browser checks и приложи доказателства.
4. Peer review не е направена; обмен на repo и регресионни commits след истинска рецензия.
5. Rate limiter е in-memory, за един процес; Python http.server е учебна реализация, не hardened production stack. При растеж – WSGI/ASGI сървър, shared rate limit, мониторинг. Довереният оператор отговаря за проверка на локалните имейли.

## 8. Model feature
Gemini 2.5 Flash. Само доброволно въведена идея + инструкции се изпращат. Официален ценоразпис проверен на 24.11.2026: https://ai.google.dev/gemini-api/docs/pricing/ — $0.30/1M input text и $2.50/1M output (вкл. thinking). Примерна сметка за 300 input + 200 output: 300×0.30/1 000 000 + 200×2.50/1 000 000 = $0.00059. Това е оценка, не измерено извикване. При промяна на модел/цена преизчисли. AC-8 проверява липса на ключ, грешен отговор и fake success. Реалният доставчик предстои.

## 9. MCP
Локален stdio server с пет проектни инструмента и два учебни. Токенът се проверява от нормалната Services.session при всяко извикване. Няма администраторски права или публичен MCP endpoint; не е необходимо да се излага на интернет. HTTP и MCP използват общ бизнес слой. AC-9 проверява протокол и права. Реален Gemini CLI клиент предстои.
