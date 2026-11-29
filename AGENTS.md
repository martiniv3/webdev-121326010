# Instructions for the agent

## Project
ClubEvents е платформа за студентски клубни събития. Прочети SPEC.md преди всяка промяна.

## Commands
- Install: `python -m pip install -r requirements.txt -r requirements-dev.txt`
- Run: `npm run seed` (само development), `npm start`
- Test: `npm test`
- Coverage: `npm run coverage` (80% общо Python, 100% service; branch включен)
- MCP server: `npm run --silent mcp`
- Traceability: `npm run traceability`
- UI: `python -m playwright install chromium`, `npm run test:ui`

## Conventions
Python 3.12, snake_case, HTTP Problem със status и четим текст. Не връщай парола, session hash или OAuth state в DTO. Номерирани миграции. JSON, UTC, параметризирани SQL заявки.

## Layers
- HTTP: app/http.py → Services в app/services.py → app/repository.py → app/db.py → DB.
- MCP: mcp-server/server.py → същите Services → същите данни.
- UI: public/index.html, app.js, style.css; DOM textContent вместо innerHTML за потребителски данни.
- Правилата са в Services; SQL е в Repository. Техническият health endpoint проверява DB.

## The model feature
- Gemini API се извиква само от app/model.py; GEMINI_API_KEY е в средата.
- Валидация, timeout, deterministic fallback; тествай с fake client, без мрежа. Няма запис на чернова до потвърждение. Не логвай идеи.

## The MCP server
- mcp-server/server.py, JSON-RPC stdio без SDK; MCP_SESSION_TOKEN е нормална сесия.
- Не допускай директни SQL заявки от MCP. Нов инструмент се добавя и в SPEC.md.

## Tests and coverage
- Всеки AC-n има автоматичен тест. За бизнес отказ тествай и HTTP status, и състояние на БД.
- 100% service и 80% общ Python, с branch coverage. UI браузърните тестове се изпълняват отделно.

## Always ask before
- Изтриване на файлове, промяна на изпълнена миграция или инсталиране на зависимост.
- Push, tag, deploy, промяна на CI, прагове, права, OAuth или MCP инструменти.
- Достъп до .env или реални ключове, изпращане на данни към външен модел.

## Never
- Не публикувай тайни, не отслабвай тест или праг за зелен CI.
- Не заобикаляй услугите от HTTP/MCP, не логвай лични данни или токени.
- Не измисляй резултати от тестове, usage, peer review или deployment.
