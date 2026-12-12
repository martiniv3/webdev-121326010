# MCP server – ClubEvents

JSON-RPC 2.0, newline-delimited JSON по stdin/stdout, без SDK. Стартира се от корена:

```sh
npm run --silent mcp
```

Съобщенията на оригиналната проверка са в `messages.jsonl`. При `initialize` се договаря версия, `tools/list` връща име, описание и схема, а `tools/call` извиква инструмент. За notifications няма отговор. На stdout се записват само протоколните отговори.

За лекциите не трябва token. За проектни данни първо `npm run seed`, после:

```sh
python3 -m app.admin token --email student@example.test
```

Въведете локалната демо парола. Копирайте изведения token като `MCP_SESSION_TOKEN` в локалната `.env` или environment. Не го commit-вайте. Действителният токен изтича за 24 часа и може да бъде отнет чрез logout (на същата сесия). Стартирайте MCP. `upcoming_events`, `my_registrations`, `register`, `cancel_registration`, `draft_event` използват същите service функции като API; последният изисква организатор.

Локална smoke проверка на процеса:

```sh
node mcp-server/check-local.mjs
```

Оригинална проверка от упражнение 1:

```sh
node mcp-server/check.mjs -- npm run --silent mcp
```

Проверката мина 12/12 срещу Python сървъра на 12.12.2026. Списъкът в `lectures.json` следва 12-те лекции от [актуалната програма](https://webdev-course.tu-sofia.workers.dev/en/#syllabus).

## Протоколна сесия на 12.12.2026

Локален Python MCP клиент стартира `npm run --silent mcp` с временна SQLite база и изпрати заявките по stdio. Клиентът извика инструментите изрично за проверка на протокола.

| Заявка | Наблюдаван отговор |
| --- | --- |
| `initialize` | Сървър `clubevents`, протокол `2025-11-25`. |
| `tools/list` | `find_lecture`, `list_lectures`, `upcoming_events`, `my_registrations`, `register`, `cancel_registration`, `draft_event`. |
| `find_lecture` с номер 5 | `isError: false`. „Lecture 5: What the agent built, part 1. Topics: HTTP, REST vs GraphQL, data modeling, ORM, layers“. |
| `find_lecture` с номер 99 | `isError: true`. „There is no such lecture. Available numbers: 1 to 12.“ |
| `upcoming_events` без сесия | `isError: true`. „Влезте в профила си.“ |

## Експеримент с описание на инструмент

На 12.12.2026 проведох два опита с GitHub Copilot в Agent режим в Codespaces. Използвах изолирано копие на Python сървъра от `ba1343a` с временна SQLite база. VS Code откри седем инструмента, а Copilot Fusion избра `MAI Code 2 Flash` и в двата опита.

В двата чата изпратих един и същ текст, без да назовавам инструмент:

> What does lecture 5 cover? Use an available MCP tool based on its description. Use only MCP and do not read files, run terminal commands, edit anything, or search the web. If no suitable MCP tool is available, say so.

| Опит | Описание, видимо за Copilot | Избран инструмент и резултат |
| --- | --- | --- |
| Първи чат | `Return the title and topics of one course lecture by number.` | `find_lecture` с `{"number":5}`. Copilot обобщи заглавието и темите на лекцията. |
| Нов чат след рестарт на MCP | `Return information for a supplied number.` | `find_lecture` с `{"number":5}`. Copilot върна същото заглавие и теми. |

Промених само описанието в изолираното копие и след втория опит го възстанових. По-краткото описание не промени избора в тези два опита. Името `find_lecture` остана достатъчно конкретно, а въпросът посочваше лекция и номер.

[Записът за първоначалната JavaScript версия](https://github.com/martiniv3/webdev-121326010/blob/4d1e3a3d0e954f8588482cb22a664cc51f6f822e/mcp-server/README.md#the-description-experiment) е от по-ранния експеримент в упражнение 1.
