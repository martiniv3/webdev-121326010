# MCP server – ClubEvents

JSON-RPC 2.0, newline-delimited JSON по stdin/stdout, без SDK. Стартира се от корена:

```sh
npm run --silent mcp
```

Примерни съобщения в `messages.jsonl`. При `initialize` се договаря версия, `tools/list` връща име/описание/schema, `tools/call` извиква инструмента. Notifications нямат response. stdout е само протокол; не пишете логове там.

За лекциите не трябва token. За проектни данни първо `npm run seed`, после:

```sh
python3 -m app.admin token --email student@example.test
```

Въведете локалната демо парола. Копирайте изведения token като `MCP_SESSION_TOKEN` в локалната `.env` или environment. Не го commit-вайте. Действителният токен изтича за 24 часа и може да бъде отнет чрез logout (на същата сесия). Стартирайте MCP. `upcoming_events`, `my_registrations`, `register`, `cancel_registration`, `draft_event` използват същите service функции като API; последният изисква организатор.

Локална smoke проверка на процеса:

```sh
node mcp-server/check-local.mjs
```

Официална проверка след копиране в курса (запазете оригиналния `check.mjs`, `messages.jsonl`, `lectures.json`):

```sh
node mcp-server/check.mjs -- npm run --silent mcp
```

В Gemini CLI в codespace проверете `gemini mcp add --help`, добавете stdio server с `gemini mcp add clubevents npm run --silent mcp` (ако синтаксисът на версията изисква `--`, следвайте help), отворете Gemini, изпълнете `/mcp`, задайте въпрос „Какви събития предстоят?“ без да назовавате tool. Проверете резултата и после изпробвайте друга формулировка на tool описанието. Не давайте token в prompt; той се подава чрез средата. Ако използвате env config на клиента, не commit-вайте файл с токена.

## Запис от реална сесия с агент
Не е проведена Gemini CLI сесия тук. Добавете действителна подкана, избрания tool, съкратен резултат (без лични данни) и дата след свързването.

## Експеримент с описание
1. Запишете какво избира агентът с текущото описание на `upcoming_events`.
2. Временно направете описанието по-неясно в локален branch и задайте същия въпрос; възстановете го.
3. Запишете наблюдаваната разлика и причината, поради която описанието има значение. Не измисляйте наблюдения.
