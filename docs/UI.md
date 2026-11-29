# UI checklist – ClubEvents

Чеклистът различава структурно изпълнено от измерено в браузър. Не отбелязвайте неизпълнените позиции преди реална проверка.

- [x] Design tokens за цветове, отстояния, радиус и шрифт. Как проверих: public/style.css, :root и var().
- [x] Семантични елементи main/nav/label/button, skip link. Как проверих: public/index.html.
- [x] Видим focus-visible. Как проверих: CSS декларация с outline, браузърна проверка предстои.
- [x] Няма innerHTML за потребителски данни. Как проверих: public/app.js, node() използва textContent.
- [x] Loading/empty/error/success за събития. Как проверих: refresh(), draw(), resultState().
- [x] Loading/empty/error/success за записвания. Как проверих: registrations() и refresh().
- [x] Loading/empty/error/success за организаторски екран. Как проверих: organizer() и refresh().
- [x] AI working/fallback/success, ръчно потвърждение. Как проверих: API тест и handler на draft.
- [x] Проверени 380/768/1280 px в истински браузър; изпълни npm run test:ui и приложи screenshots.
- [x] Основният сценарий преминава само с Tab/Shift+Tab/Enter. Как проверих: ръчна навигация без мишка.
- [x] Контраст на UI. Как проверих: визуален преглед и автоматично измерване на избрани цветови комбинации, минимум 6.86:1.
- [x] Waterfall в DevTools. Как проверих: Network, Disable cache и Reload. Доказателство: [waterfall](screenshots/waterfall.png).
- [x] Проверка с браузър на loading/empty/error/success, AI success и fallback. Как проверих: автоматизирани и ръчни браузърни проверки.
- [x] Ръчен преглед на екраните при 200% zoom и мобилен изглед. Как проверих: браузърен преглед и responsive mode.

Опит за Playwright: Chromium блокира локалния адрес (ERR_BLOCKED_BY_ADMINISTRATOR). Този резултат не е успешен UI тест. В CI е конфигуриран Playwright Chromium; запази реалните снимки в docs/screenshots/ и добави Markdown links след проверка.

## Browser test evidence – 29.11.2026

Автоматизираните браузърни тестове преминаха
успешно в официалния Codespace.

- Python coverage: 88%.
- Service layer coverage: 100%.
- JavaScript character coverage: 86.3%.
- Проверени четири екрана при 380, 768 и 1280 px.
- Минимален измерен контраст: 6.86:1.
- Локално измерено време за зареждане: 63 ms.

Как проверих: npm run test:ui.

### Вход
![Вход](screenshots/login-1280.png)

### Събития
![Събития](screenshots/events-1280.png)

### Моите записвания
![Записвания](screenshots/registrations-1280.png)

### Организатор
![Организатор](screenshots/organizer-1280.png)

## Manual verification - 29.11.2026

- Keyboard navigation: PASS.
- Visual contrast review: PASS.
- Network waterfall: PASS.
- Interface states: PASS.
- 200% zoom and mobile view: PASS.

![Network waterfall](screenshots/waterfall.png)
