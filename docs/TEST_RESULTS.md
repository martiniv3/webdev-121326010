# Test results — 24.11.2026

Действителни локални проверки в предоставената среда: Python 3.13.5, Node 22.16.0, SQLite; не е GitHub CI. Проектът е съвместим по синтаксис с Python 3.12; CI е настроен за него, но не е изпълнен тук.

| Команда | Резултат |
|---|---|
| npm run seed + Python HTTP startup + curl /health, /api/login, /api/events | 200; 4 бъдещи събития, 1 запълнено |
| npm test | 11/11 успешно |
| npm run traceability | AC-1 до AC-11 успешно |
| npm run coverage | 88% общ Python (752 statements, 82 missed, 228 branches, 16 partial), 100% service (195 statements, 54 branches) |
| node mcp-server/check-local.mjs | PASS, 8 JSON-RPC отговора; notification без отговор |
| node --check public/app.js | успешно |
| python -m py_compile | успешно |
| WCAG формула, 10 двойки текст/фон | изчислена отделно чрез contrast() в tests/browser_check.py; не е пълна браузърна проверка |
| npm run test:ui | блокирано: Chromium net::ERR_BLOCKED_BY_ADMINISTRATOR за localhost |
| PostgreSQL, Docker, GitHub CI, live OAuth/Gemini | конфигурирани, но неизпълнени тук |

Проверката на API failure умишлено симулира недостъпна БД; редът ERROR:root:Request failed (/api/events) е очакван и тестът минава. Не е реален срив в успешния сценарий.

## Coverage output

```text
OK
Name                   Stmts   Miss Branch BrPart  Cover   Missing
------------------------------------------------------------------
app/__init__.py            0      0      0      0   100%
app/admin.py              69     28     24      1    60%   45-72, 74
app/config.py             18      4      8      1    65%   8-11
app/db.py                 52      4     14      3    89%   18-20, 27->29, 40
app/http.py              181     18     68      6    90%   29, 32, 49-50, 72, 81-82, 86, 89-90, 101, 178->181, 189-194, 196
app/model.py              30      1      6      1    94%   15
app/oauth.py              46      8     10      0    79%   47-54
app/repository.py         64      1      2      1    97%   97
app/services.py          195      0     54      0   100%
mcp-server/server.py      97     18     42      3    82%   29, 43, 87-89, 93-105, 107
------------------------------------------------------------------
TOTAL                    752     82    228     16    88%
Name              Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------
app/services.py     195      0     54      0   100%
-------------------------------------------------------------
TOTAL               195      0     54      0   100%

```
