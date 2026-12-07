"""Browser integration checks with real HTTP server, SQLite and Chromium."""
import sys, tempfile, threading, os, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright, expect
from app.http import Application
from app.admin import seed

def contrast(a,b):
    def lum(s):
        vals=[int(s[i:i+2],16)/255 for i in (1,3,5)]
        vals=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals]
        return sum(v*w for v,w in zip(vals,(.2126,.7152,.0722)))
    l,h=sorted((lum(a),lum(b)));return (h+.05)/(l+.05)

def run():
    with tempfile.TemporaryDirectory() as tmp:
        a=Application({'db':str(Path(tmp)/'test.db'),'production':False,'base':'http://localhost:3000'},lambda x: (_ for _ in ()).throw(TimeoutError()))
        seed(a.services);server=a.server();url='http://127.0.0.1:'+str(server.server_port);a.settings['base']=url;thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with sync_playwright() as p:
                chromium=os.environ.get('CHROMIUM_PATH');browser=p.chromium.launch(executable_path=chromium or None,headless=True,args=['--no-sandbox']);page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                coverage={}
                cdp=page.context.new_cdp_session(page);cdp.send('Profiler.enable');cdp.send('Profiler.startPreciseCoverage',{'callCount':True,'detailed':True})
                def record():
                    for script in cdp.send('Profiler.takePreciseCoverage')['result']:
                        if not script['url'].endswith('/app.js'):continue
                        for fn in script['functions']:
                            for r in fn['ranges']:
                                key=(r['startOffset'],r['endOffset']);coverage[key]=coverage.get(key,0)+r['count']
                def screen(path,heading):
                    page.goto(url+path);expect(page.get_by_role('heading',name=heading,exact=True)).to_be_visible();
                    for width in (380,768,1280):
                        page.set_viewport_size({'width':width,'height':900});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(path,width)
                    record()
                    if os.environ.get('UI_SCREENSHOTS'):
                        folder=Path(os.environ['UI_SCREENSHOTS']);folder.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(folder/(path.strip('/')+'-1280.png')),full_page=True)
                def login(email):
                    screen('/login','Вход в профила');page.get_by_label('Имейл').fill(email);page.get_by_label('Парола').fill('wrong');page.get_by_role('button',name='Вход',exact=True).click();expect(page.get_by_text('Грешен имейл или парола.')).to_be_visible();page.get_by_label('Парола').fill('DemoOnly2026!');record();page.get_by_label('Парола').press('Enter');expect(page.get_by_role('heading',name='Предстоящи събития')).to_be_visible()
                page.goto(url+'/events');expect(page).to_have_url(url+'/login');login('student@example.test');screen('/events','Предстоящи събития');expect(page.locator('.event-card')).to_have_count(4)
                page.get_by_label('Търси събитие').fill('несъществуващо');expect(page.get_by_text('Няма събития, които отговарят на условията.')).to_be_visible();page.get_by_label('Търси събитие').fill('');page.get_by_label('Свободни места').select_option('free');expect(page.locator('.event-card')).to_have_count(3);page.get_by_label('Свободни места').select_option('all')
                full=page.locator('.event-card').filter(has_text='Кино и разговор');expect(full.get_by_role('button',name='Запиши се')).to_be_disabled()
                first=page.locator('.event-card').first.get_by_role('button',name='Запиши се');first.focus();assert page.evaluate('getComputedStyle(document.activeElement).outlineStyle')=='solid';page.keyboard.press('Enter');expect(page.get_by_text('Успешно записване!')).to_be_visible();record();screen('/registrations','Моите записвания');expect(page.locator('.event-card')).to_have_count(1);page.get_by_role('button',name='Отмени записването').focus();page.keyboard.press('Enter');expect(page.get_by_text('Все още нямате записвания.',exact=False)).to_be_visible();record()
                page.route('**/api/registrations',lambda route:route.fulfill(status=503,content_type='application/json',body='{"message":"Тестова грешка."}'));page.reload();expect(page.get_by_text('Тестова грешка.')).to_be_visible();page.unroute('**/api/registrations');page.get_by_role('button',name='Опитай отново').click();expect(page.get_by_text('Все още нямате записвания.',exact=False)).to_be_visible();record();page.get_by_role('button',name='Изход').click();expect(page).to_have_url(url+'/login')
                login('organizer@example.test');screen('/organizer','Управление на събития');page.get_by_label('Идея за събитие').fill('Работилница по програмиране');page.get_by_role('button',name='Генерирай предложение').click();expect(page.get_by_text('AI не е достъпен.',exact=False)).to_be_visible();expect(page.get_by_label('Заглавие')).to_have_value('Работилница по програмиране');expect(page.locator('.event-card')).to_have_count(2);a.model_client=lambda _: {'title':'AI заглавие','summary':'AI резюме','tags':['Технологии']};page.get_by_role('button',name='Генерирай предложение').click();expect(page.get_by_text('AI предложението е готово.',exact=False)).to_be_visible();expect(page.get_by_label('Заглавие')).to_have_value('AI заглавие');page.get_by_label('Място').fill('Зала 1');page.get_by_label('Дата и час').fill('2099-01-01T12:00');page.get_by_role('button',name='Запази събитие').click();expect(page.get_by_text('Събитието е запазено.')).to_be_visible();expect(page.locator('.event-card')).to_have_count(3)
                card=page.locator('.event-card').filter(has_text='AI заглавие');card.get_by_role('button',name='Редактирай').click();page.get_by_label('Заглавие').fill('Редактирано');page.get_by_role('button',name='Запази събитие').click();expect(page.locator('.event-card').filter(has_text='Редактирано')).to_have_count(1);card=page.locator('.event-card').filter(has_text='Редактирано');card.get_by_role('button',name='Участници').click();expect(card.get_by_text('Няма участници.')).to_be_visible();page.once('dialog',lambda d:d.accept());card.get_by_role('button',name='Изтрий').click();expect(page.get_by_text('Събитието е изтрито.')).to_be_visible();expect(page.locator('.event-card')).to_have_count(2);record()
                metrics=page.evaluate('''() => ({requests:performance.getEntriesByType('resource').map(r=>({name:new URL(r.name).pathname,ms:Math.round(r.duration)})),load_ms:Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd)})''')
                pairs=[('#14263b','#ffffff'),('#14263b','#f5f7fb'),('#43566b','#ffffff'),('#43566b','#f5f7fb'),('#164c83','#ffffff'),('#164c83','#dbe9f9'),('#9c2437','#ffffff'),('#9c2437','#f5f7fb'),('#17623f','#ffffff'),('#17623f','#f5f7fb')]; ratios={f'{x}/{y}':round(contrast(x,y),2) for x,y in pairs};assert min(ratios.values())>=4.5;assert not errors,errors
                # V8 ranges are UTF-16 offsets; use most specific range for each character.
                length=max(end for start,end in coverage);used=0
                for i in range(length):
                    ranges=[(end-start,count) for (start,end),count in coverage.items() if start<=i<end];used+=bool(ranges and min(ranges)[1])
                assert length > 0, "No JavaScript coverage collected"
                assert used * 100 >= 80 * length, f"JavaScript coverage below 80%: {100*used/length:.1f}%"
                print('PASS: browser login, events, filters, keyboard, registrations, error/retry, organizer CRUD and model fallback/success; all 4 screens at 380/768/1280.');print('WCAG text contrast:',json.dumps(ratios));print('Local request timing (organizer, includes interactions):',json.dumps(metrics));print(f'V8 JavaScript character coverage (browser run): {100*used/length:.1f}%');browser.close()
        finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':run()
