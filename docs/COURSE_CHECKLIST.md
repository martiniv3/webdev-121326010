# Съответствие с 30-те точки

Източник: https://webdev-course.tu-sofia.workers.dev/bg/guides/project/ (24.11.2026). „Код“ означава реализирано в проекта, „локално“ означава действителен тест, „остава“ означава не е проверено/довършено. Не е официална оценка.

Таблицата по-долу е запис от 24.11.2026. За текущите резултати по упражнения 1–4 виж [доклада за готовност](../READINESS.md), [спецификацията](../SPEC.md) и [проверките на MCP](../mcp-server/README.md).

| № | Изискване | Доказателство / статус |
|---:|---|---|
| 1 | Backend, frontend, DB в публично GitHub repo | Код в app/public/migrations; публично repo остава |
| 2 | ≥3 обекта и N:M | users, clubs, events, registrations; AC-1/3 |
| 3 | REST | app/http.py, docs/API.md, локални HTTP тестове |
| 4 | Номерирани миграции | 001–003; AC-11 |
| 5 | Публичен адрес | Render/Neon конфигурация; deploy остава |
| 6 | Без тайни в repo | .gitignore, .env.example; студентска git history остава |
| 7 | Локален вход, хеш | scrypt; AC-1 |
| 8 | Социален вход | Google OAuth, fake HTTP flow AC-7; live остава |
| 9 | Един акаунт/потвърден имейл | google_user, AC-7 |
| 10 | Собственост в service | owned/cancel, AC-4/5/6 |
| 11 | Модел и обосновка | Gemini text, SPEC.md, истински provider остава |
| 12 | Извън HTTP слоя | app/model.py |
| 13 | Timeout/fallback | AC-8; мрежов timeout |
| 14 | Валидация | AC-8, допустими етикети и дължини |
| 15 | Fake client | AC-8 |
| 16 | Изходящи данни описани | SPEC.md |
| 17 | MCP от ex1 | stdio JSON-RPC, без SDK; лично написване/преглед остава |
| 18 | ≥3 проектни tools и описания | 5 + 2 учебни; AC-9 |
| 19 | Общи service функции | AC-9 и repository слой |
| 20 | Сесиен token | AC-9; невалиден и друг собственик отказани |
| 21 | Design tokens | public/style.css, код |
| 22 | 380/768/1280 | CSS и browser test; визуално потвърждение остава |
| 23 | Loading, empty, error, success | public/app.js; browser evidence остава |
| 24 | Клавиатура, видим фокус | semantic controls, CSS; ръчна проверка остава |
| 25 | Контраст ≥4.5:1 | цветова формула и тест; цялостна проверка остава |
| 26 | AI loading/error | JS; AC-8 backend, UI evidence остава |
| 27 | SPEC и AGENTS | налични работни чернови, личен преглед остава |
| 28 | AC номера и тестове | 11/11, npm run traceability |
| 29 | ≥80% coverage | 88% Python, 100% service; JS coverage още неизмерено |
| 30 | Може да обясни всяка технология | docs/DEFENSE_GUIDE.md; зависи от студента |

## Упражнения
- Ex1: MCP protocol и два учебни инструмента; реална сесия/експеримент и оригинален check остават.
- Ex2: SPEC, AGENTS, първи вертикален поток; лична спецификация, plan/diff/commits и официална самопроверка остават.
- Ex3: записване, отмяна, миграция, REST/MCP, тестове, архитектура; лични checkpoints и commits остават.
- Ex4: Docker, Neon/Render, CI, health, readiness, UI; live и доказателства остават.
- Ex5: REVIEW/DEFENSE работни чернови; партньор, независими прегледи, действителни находки и test/fix commits остават.

## Официални материали
- https://webdev-course.tu-sofia.workers.dev/bg/guides/setup/
- https://webdev-course.tu-sofia.workers.dev/bg/guides/project/
- https://webdev-course.tu-sofia.workers.dev/bg/guides/defense/
- https://webdev-course.tu-sofia.workers.dev/bg/resources/exercises/1/
- https://webdev-course.tu-sofia.workers.dev/bg/resources/exercises/2/
- https://webdev-course.tu-sofia.workers.dev/bg/resources/exercises/3/
- https://webdev-course.tu-sofia.workers.dev/bg/resources/exercises/4/
- https://webdev-course.tu-sofia.workers.dev/bg/resources/exercises/5/
- https://github.com/MrKotov/webdev-course-template
