# Defense – работни бележки за лично преглеждане

Това е помощен план, не доказателство за лично авторство или проведена защита. Прочети кода и формулирай със свои думи решенията си. Допълнителен подробен план: docs/DEFENSE_GUIDE.md.

## Decisions I can defend
- Where the rules live: app/services.py. HTTP и MCP споделят един метод за записване. SQL в Repository; транзакции в Database.
- Data model: users, clubs, events, registrations и таблици за sessions/oauth_states; many-to-many чрез registrations.
- Authentication: scrypt, state, PKCE, verified UserInfo и общ session token; доверено provision-ване на локалните акаунти.
- Model: Gemini, текстова чернова, валидиране и fallback без запис.
- Evidence: npm test, npm run coverage, npm run traceability; проверка с истински Google/Neon/браузър предстои.

## The thing in this repository I did not write and cannot explain
Студентът трябва да прегледа и да назове лично частите, които още не може да обясни; началният код е създаден с агент. Добри кандидати за учене: SELECT FOR UPDATE, PKCE, JSON-RPC handshake и branch coverage.

## Known gaps
Публичен deploy и реален OAuth/AI, PostgreSQL тест, действителна peer review и визуална проверка са недовършени. Това са граници на текущия резултат, не преминати критерии.
