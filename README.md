# ClubEvents | Клубни събития

Уеб приложение за дисциплината „Програмиране за Интернет“, ТУ – София. Студентите виждат бъдещи събития, резервират място и управляват своето участие; организаторите управляват събитията на клуба и могат да генерират чернова чрез Gemini.

## Бърз старт (локално / Windows)

1. Разархивирайте папката ClubEvents и я отворете във VS Code или терминал. Трябват Python 3.12+ и Node.js 22+ (за npm командите). В GitHub Codespaces са налични от шаблона на курса.
2. От корена на проекта изпълнете:

```sh
npm run seed
npm start
```

Локалният режим не изисква pip install за стартиране: SQLite и HTTP са от стандартната библиотека. Seed създава `clubevents.db`, локалните тестови акаунти и четири бъдещи събития. `npm start` слуша на 3000. Отворете http://localhost:3000 (не отваряйте index.html като файл). Не затваряйте терминала, докато ползвате сайта. Ctrl+C спира сървъра.

Ако npm не е наличен, същото е `python -m app.admin seed` и `python -m app.http` (на Linux/Codespaces `python3`).

### Демо акаунти — само development, измислени данни

| Имейл | Роля |
|---|---|
| student@example.test | Член |
| second@example.test | Друг член |
| organizer@example.test | Организатор на Технологичен клуб |
| culture@example.test | Организатор на Клуб Култура |

Парола за всички локални .test акаунти: `DemoOnly2026!` (не е реална тайна и никога не се използва в production). Събитието „Кино и разговор“ е запълнено. Другите имат свободни места. Събитията са с дати спрямо момента на първия seed. Ако са остарели, спрете сървъра, преместете стария локален DB файл като резервно копие и пуснете seed отново. Не правете това с истински данни.

### Какво да покажете за 5 минути

- Влезте като студент, запишете се за първото събитие, проверете „Моите записвания“, отменете го. Покажете запълнено събитие.
- Излезте и влезте като организатор, генерирайте предложение от идея, въведете място, бъдеща дата и капацитет, запазете. Редактирайте го; покажете участниците и изтрийте тестовото събитие.
- Без Gemini ключ ще видите ясно означен локален fallback; с настроен ключ покажете и истинския модел. Въведената идея не се записва без бутон „Запази събитие“.

## Автоматични тестове

```sh
python -m pip install -r requirements-dev.txt -r requirements.txt
npm test
npm run traceability
npm run coverage
python -m playwright install chromium
npm run test:ui
```

На Windows `python`, в Codespaces `python3`. Coverage изисква `coverage`, браузърният тест – Playwright. При Linux системни зависимости: `python3 -m playwright install --with-deps chromium`. Тестовете използват временна SQLite база, не засягат демо данните. CI отделно използва PostgreSQL 16 (`TEST_POSTGRES_URL` трябва да сочи към празна тестова база; тестовете изтриват редовете в нея). CI също изгражда Docker image.

Локално потвърдено: 11 интеграционни теста, 11 проследими критерия, 88% Python coverage с branch, 100% app/services.py. Не е измерено покритието на JavaScript; има отделен browser test (опитът в текущата среда е блокиран от политика на Chromium). Виж `docs/TEST_RESULTS.md`.

## Предаване през GitHub Codespaces

Използвайте официалния [шаблон](https://github.com/MrKotov/webdev-course-template) и публично repo `webdev-ВАШИЯТ_ФАКУЛТЕТЕН_НОМЕР`. Копирайте съдържанието на папката ClubEvents в корена, включително скритите файлове. Запазете оригиналните course checks, `.devcontainer` на курса (ако вече е настроен), `mcp-server/lectures.json`, `messages.jsonl`, `check.mjs` от актуалния шаблон. Нашият `server.py` трябва да остане. Не качвайте .env, .db, .coverage, .venv. Официалният шаблон е водещ за самопроверките, а `checks/traceability.mjs` е допълнителна проверка на този проект. В архива има примерен devcontainer, но няма претенция, че е идентичен с официалния.

В Codespaces:

```sh
python3 -m pip install -r requirements-dev.txt -r requirements.txt
npm run seed
export BASE_URL="https://${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
npm start
```

Отворете forwarded port 3000 от панел Ports. BASE_URL трябва да съвпада точно с origin на браузъра (без trailing slash), иначе защитата от CSRF отказва запис. Ако промените порта, променете и URL. За localhost използвайте http://localhost:3000, не 127.0.0.1, освен ако BASE_URL е съответно настроен.

Git: `git status`, `git diff`, `git add -A`, `git commit -m "Implement club events project"`, `git push`. Правете последващите контролни commits след лична проверка; не симулирайте история за вече извършени упражнения. В GitHub Actions следете CI.

## Google OAuth и Gemini

1. Копирайте `.env.example` като `.env`. Не го commit-вайте. За Google Cloud създайте OAuth web application, задайте consent screen, добавете test users, запишете точния redirect URL `http://localhost:3000/auth/google/callback` за локално и `https://ВАШИЯТ_RENDER_АДРЕС/auth/google/callback` за production. Въведете client ID и secret в `.env` локално или в Render environment.
2. В Google AI Studio създайте Gemini API key; сложете стойността само в `.env`/Render. `GEMINI_MODEL` е конфигурируем; проверете наличността на модела в своя акаунт. Без ключ приложението работи с fallback.
3. Рестартирайте сървъра. Google бутонът се показва, когато има ID и secret. Реален OAuth тест: provision-нете локален акаунт с действителния **ваш** Google имейл, проверете входа с парола, запишете се, излезте и влезте с Google; трябва да видите същото записване. Не provision-вайте чужд имейл без проверка.

## Render + Neon (публичен HTTPS адрес)

1. Създайте Neon проект и база. Вземете connection string за PostgreSQL (с TLS). Не споделяйте стойността.
2. Качете repo-то в GitHub. Render → New Web Service → repo → Docker runtime, free/подходящ план, health check `/health`. `render.yaml` е конфигурация за Blueprint, или настройте ръчно.
3. В Render environment добавете `APP_ENV=production`, `DATABASE_URL`, `BASE_URL` (реалният HTTPS адрес на услугата), `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GEMINI_API_KEY` и `GEMINI_MODEL`. Render предоставя PORT. Ако Google данните, HTTPS адресът или PostgreSQL липсват, production няма да стартира.
4. В Google Cloud впишете точния callback за Render и test users. Deploy. Миграциите се изпълняват при старт. Отидете на `/health`. Не използвайте локалния SQLite файл на Render.
5. За истинските акаунти и клуб: от Codespaces, на доверения терминал, задайте DATABASE_URL на **вашата Neon база** в средата/локален .env, инсталирайте `requirements.txt` и изпълнете:

```sh
python3 -m app.admin create-user --email ВАШИЯТ_ИМЕЙЛ --name "Организатор" --role organizer --club "Технологичен клуб"
python3 -m app.admin create-user --email ВТОРИ_ПОТВЪРДЕН_ИМЕЙЛ --name "Член" --role member
```

CLI пита за парола интерактивно (минимум 10 знака). Не я слагайте в командата. Операторът трябва да е проверил собствеността на имейла. Не използвайте локалните демо credentials в production. Може да се създадат други членове чрез Google OAuth. От UI организаторът създава събития за своя клуб. Демо seed е забранен в production и при PostgreSQL URL.

6. Проверете публичен HTTPS, OAuth, Gemini, записване, отмяна, owner denial, persistence след redeploy. В `course.json` попълнете реален `liveUrl`. Допълнете `READINESS.md` с резултати и `docs/UI.md` със снимки. В „Моят курс“ подайте repo и live URL според формуляра.

## MCP (упражнение 1 и проект)

Виж `mcp-server/README.md`. За проектните инструменти трябва нормален сесиен токен. Той е равностоен на парола за срока на сесията, не го публикувайте. MCP може да работи локално или с Neon, но винаги срещу същата DB като приложението. Няма администраторски ключ. 

## Файлова структура

| Файл / папка | Роля |
|---|---|
| app/http.py | HTTP REST маршрути, cookies, статус кодове и статични файлове |
| app/services.py | Бизнес правила, роли, капацитет, сесии, DTO |
| app/repository.py | SQL операции, без решения за права |
| app/db.py | DB адаптер, транзакции и миграции |
| app/oauth.py | Google state, PKCE, code exchange и UserInfo |
| app/model.py | Gemini client, validation и fallback |
| app/admin.py | миграции, локални демо данни, provision и MCP token |
| public/ | HTML екрани, JavaScript, CSS дизайн токени |
| migrations/ | SQL схема (001, 002, 003) |
| mcp-server/ | JSON-RPC stdio MCP server и проверка |
| tests/ | интеграционни и браузърни тестове |
| Dockerfile, render.yaml | Docker/Render configuration |
| .github/workflows/ci.yml | CI: тестове, прагове, PostgreSQL, UI, Docker |
| SPEC.md, AGENTS.md | задание, критерии, правила за агент |
| AGENT_LOG.md, USAGE.md | действително документирана работа и usage |
| READINESS.md, REVIEW.md, DEFENSE.md | чернови за лични проверки и защита |
| docs/ | API, checklist, тестови доказателства и инструкции |

## Статус и изисквания на курса

Проектът е локално тествана референтна реализация, а не вече предаден/защитен студентски проект. Публично repo, deployment, истински Google/Gemini, PostgreSQL и Docker/CI execution, UI screenshot evidence, реален agent session и peer review са неизвършени в настоящата среда. `docs/COURSE_CHECKLIST.md` изброява всичките 30 точки. Според курса SPEC.md, някои записи и преценките от упражненията трябва да бъдат лично проверени/написани от студента; наличните чернови са помощни, не подменят тези дейности. Крайният срок за регистриране на темата в публикуваното задание е 20.11.2026, защити до 18.12.2026; ако темата не е регистрирана, свържете се с преподавателя незабавно.
