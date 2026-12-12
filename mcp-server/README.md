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

[Записът от упражнение 1 за JavaScript версията](https://github.com/martiniv3/webdev-121326010/blob/4d1e3a3d0e954f8588482cb22a664cc51f6f822e/mcp-server/README.md#the-description-experiment) съдържа първоначалната сесия и резултата от промяната в описанието. За текущата Python версия остава нова агентска сесия.

1. В Codespaces отвори Copilot Chat в Agent mode или Gemini CLI. Настройките за MCP са в `.vscode/mcp.json` и `.gemini/settings.json`.
2. Попитай „Какво обхваща лекция 7?“ без да посочваш инструмент. Запиши какво избира агентът и какъв отговор връща.
3. В отделен локален клон промени само описанието на `find_lecture`, повтори въпроса в нова сесия и възстанови описанието. Запиши наблюдението и отчетените кредити или токени.
