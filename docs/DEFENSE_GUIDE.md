# Подготовка за 25-минутна защита

Курсът проверява разбиране, решения и доказателства. Бележките са учебна помощ; прегледай кода и отговаряй със свои думи. Официалната защита: https://webdev-course.tu-sofia.workers.dev/bg/guides/defense/

## 1. Демо (5 минути)
Преди защита: реалният live URL трябва да е буден, /health 200, има два акаунта, събития с места и пълно събитие. Влез с парола и Google на един и същ акаунт. Запиши се, отмени, покажи конфликт и организаторска редакция. Покажи истински AI, после fallback (в отделна локална среда без ключ, не спирай публичния сайт по време на защита). Отвори repo и тестовете; не са нужни слайдове.

## 2. Въпроси и кратки обяснения

| Въпрос | Принцип, файл и решение |
|---|---|
| REST и HTTP? | Ресурси и методи, JSON; 201 created, 204 no content, 409 domain conflict. app/http.py route. REST е достатъчно за малък CRUD; GraphQL би имал излишна сложност. |
| Защо релационна БД? | Връзки, FK, UNIQUE, транзакции. migrations/001_core.sql, 002_registrations.sql. Документна БД не дава автоматично същите constraints. |
| Какво става при последното място? | app/services.py register → Repository.lock_event → DB transaction. PostgreSQL FOR UPDATE, SQLite BEGIN IMMEDIATE. Count и insert в една транзакция. Без lock две заявки виждат едно място. AC-3 тества едновременно. |
| SQL injection? | Query.run подава args отделно, не конкатенира потребителски текст. app/db.py. Постоянни SQL идентификатори. |
| DTO? | event_dto и public_user избират публични полета, не връщат password_hash. Repository връща данни към service. |
| Парола, salt и hash? | app/services.py password_hash/verify_password. scrypt е изчислително скъп, salt уникален, сравнение constant time. SHA-256 е за случайни високoентропийни session tokens, не за пароли. |
| Сесии? | Случаен 32-byte token в HttpOnly cookie, hash в sessions, expiry, revoke on logout. Нов token при вход. Secure в production и SameSite=Lax. |
| CSRF и XSS? | app/http.py Origin, Sec-Fetch-Site, X-ClubEvents header, no CORS, CSP. public/app.js textContent, не innerHTML. XSS не е същото като CSRF. |
| OAuth? | app/oauth.py begin/finish. Browser redirect → code → token exchange server-side → Google UserInfo. state защитава от login CSRF, PKCE от прихванат code. Client secret само server. |
| ID token? | Не приемаме ID token от браузъра и не го декодираме без проверка. Използваме HTTPS UserInfo с access token от успешен exchange. Ако валидираме ID token, трябва signature/issuer/audience/expiry/nonce. |
| Linking? | app/services.py google_user. Изисква verified email, sub уникален. Съществуващ доверено provision-нат локален акаунт остава същият ID. Няма непроверена публична локална регистрация. |
| Authentication vs authorization? | Services.session идентифицира; organizer/owned/cancel решават права. Чужд токен не дава чуждо право. AC-4/5/6. |
| AI функция? | app/model.py draft, gemini, fallback. Gemini текстов JSON; изпраща се само изрична идея, не профили. Валидация тип/дължина/етикети; текстови факти остават за човека. |
| Timeout и rate limits? | urllib timeout=8 за мрежова операция; exception → fallback. Ограничение HTTP 6 model заявки/мин на потребител. При голям трафик shared limiter и общ deadline. |
| AI цена? | READINESS.md: пример $0.00059 при 300 input, 200 output (официални цени проверени 24.11.2026). Реалните tokens се отчитат от доставчика. Недетерминираните отговори не се сравняват за точен текст в тест. |
| MCP? | mcp-server/server.py handle. initialize, tools/list, tools/call; description/schema позволяват на модел да избере. Няма SDK. MCP session token дава права на конкретния user. HTTP и MCP споделят Services. |
| CSR vs SSR? | HTML shell от server; JS fetch и DOM в browser. public/app.js events/registrations/organizer. SSR може да подобри първи render, но изисква template pipeline. |
| UI states? | Loading, empty, error/retry, success. Design tokens; breakpoint и focus-visible. Покажи реалния браузър след проверка. |
| Тестове и coverage? | tests/test_project.py: service + истински HTTP + fake OAuth/Gemini, race, MCP. Coverage измерва изпълнени редове и разклонения, не качество. 88% общо Python, 100% service; JS браузърни тестове отделно, още непотвърдени. |
| CI и deploy? | ci.yml runs on push/PR; тестове, coverage thresholds, PostgreSQL, Playwright, docker build. Dockerfile Python 3.12, nonroot. Render container се заменя, Neon пази данни. |
| Кои пропуски? | READINESS.md: live URL/OAuth/Gemini/Neon/CI/браузър/peer review не са потвърдени тук, http.server и in-memory limiter не са за голям production трафик. Не твърди, че са проверени без доказателство. |

## 3. Три ключови файла за отваряне
`app/services.py` (register, google_user, cancel), `app/model.py` (draft/fallback), `tests/test_project.py` (AC-3, AC-7, AC-8, AC-9). За MCP отвори `mcp-server/server.py` до тях. Във VS Code Ctrl+P по име на файл, Ctrl+F по функция.

## 4. След рецензия
Покажи действителен проблем, тест който пада преди поправката, commit test(Rn), после fix(Rn), зелен CI. Ако няма потвърден проблем, обясни доказателството срещу алармата; не измисляй рецензент, commits или находки. Запиши собствени решения в DEFENSE.md.
