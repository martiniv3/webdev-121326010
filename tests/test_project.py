import unittest, tempfile, os, json, time, threading, importlib.util, urllib.parse
from pathlib import Path
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from unittest.mock import patch
from app.db import Database
from app.services import Services, Problem, verify_password, digest, now
from app.admin import provision, seed
from app.model import draft, gemini
from app.oauth import OAuth
from app.http import Application
from app.config import config

spec=importlib.util.spec_from_file_location('mcp_server',Path(__file__).resolve().parents[1]/'mcp-server/server.py'); mcp=importlib.util.module_from_spec(spec);spec.loader.exec_module(mcp)

def future(days=3): return (datetime.now(timezone.utc)+timedelta(days=days)).isoformat()
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

class Project(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.path=str(Path(cls.tmp.name)/'test.db'); cls.db=Database(os.getenv('TEST_POSTGRES_URL',cls.path)); cls.db.migrate()
        cls.settings={'db':cls.db.url,'production':False,'base':'http://localhost:3000','google_id':'test-client','google_secret':'test-secret'}
        cls.app=Application(cls.settings,lambda d:{'title':'Предложение','summary':d,'tags':['Общност']}); cls.s=cls.app.services
        cls.server=cls.app.server(); cls.url='http://127.0.0.1:'+str(cls.server.server_port); cls.app.settings['base']=cls.url
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls): cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()
    def setUp(self):
        with self.db.transaction() as q:
            for table in ['oauth_states','sessions','registrations','events','clubs','users']:q.run('DELETE FROM '+table)
        self.app.attempts.clear(); self.app.oauth.request=self.app.oauth.fetch
        self.org=provision(self.s,'org@example.test','Organizer','Password1234!','organizer','Tech');self.a=provision(self.s,'a@example.test','Member A','Password1234!','member');self.b=provision(self.s,'b@example.test','Member B','Password1234!','member');self.other=provision(self.s,'other@example.test','Other Organizer','Password1234!','organizer','Art')
        self.club=next(c for c in self.s.clubs(self.org) if c['owner_id']==self.org['id']);self.data={'club_id':self.club['id'],'title':'Workshop','summary':'Build a website','location':'Sofia','starts_at':future(),'capacity':1,'tags':['Технологии']};self.eid=self.s.create_event(self.org,self.data)['id'];self.ta=self.s.issue(self.a);self.tb=self.s.issue(self.b);self.to=self.s.issue(self.org)
    def status(self,code,fn,*args):
        with self.assertRaises(Problem) as cm:fn(*args)
        self.assertEqual(cm.exception.status,code)
    def request(self,path,method='GET',data=None,token=None,headers=None):
        h={'X-ClubEvents':'1'};h.update(headers or {});
        if token:h['Cookie']='session='+token
        if data is not None:h['Content-Type']='application/json';data=json.dumps(data).encode()
        req=Request(self.url+path,data=data,headers=h,method=method)
        try: r=build_opener(NoRedirect()).open(req,timeout=5)
        except HTTPError as ex:r=ex
        with r:
            raw=r.read(); result=json.loads(raw) if raw and 'application/json' in r.headers.get('Content-Type','') else raw
            return r.code,result,r.headers
    def test_AC_1_login_and_database(self):  # AC-1
        """AC-1: login and database."""
        with self.db.transaction() as q:
            row=q.one('SELECT password_hash FROM users WHERE id=?',(self.a['id'],));self.assertNotIn('Password1234!',row['password_hash']);self.assertTrue(verify_password('Password1234!',row['password_hash']));self.assertEqual(len(q.all('SELECT version FROM schema_migrations')),3)
        self.assertEqual(self.s.login({'email':'A@example.test','password':'Password1234!'})['id'],self.a['id']);self.status(401,self.s.login,{'email':'a@example.test','password':'wrong'});self.status(401,self.s.login,{'email':'no@example.test','password':'wrong'});self.status(422,self.s.login,{'email':'bad','password':'x'});self.status(409,provision,self.s,'a@example.test','a','Password1234!','member')
        self.assertEqual(self.request('/health')[0],200);self.assertEqual(self.request('/api/events')[0],401);code,data,h=self.request('/api/login','POST',{'email':'a@example.test','password':'Password1234!'});self.assertEqual(code,200);self.assertEqual(data['user']['id'],self.a['id']);cookie=h['Set-Cookie'];self.assertIn('HttpOnly',cookie);self.assertIn('SameSite=Lax',cookie);token=cookie.split(';')[0].split('=',1)[1];self.assertEqual(self.request('/api/me',token=token)[1]['user']['id'],self.a['id']);self.assertEqual(self.request('/api/logout','POST',token=token)[0],204);self.assertIsNone(self.s.session(token));self.assertEqual(self.request('/login')[0],200)
    def test_AC_2_upcoming_and_personal(self):  # AC-2
        """AC-2: upcoming and personal."""
        with self.db.transaction() as q:q.run('UPDATE events SET starts_at=? WHERE id=?',(future(-2),self.eid))
        self.assertEqual(self.s.events(self.a),[]);self.status(409,self.s.register,self.a,self.eid);self.assertEqual(self.request('/api/events',token=self.ta)[1],[]);self.assertEqual(self.request('/api/clubs',token=self.ta)[0],200);self.assertEqual(self.request('/api/registrations',token=self.ta)[1],[])
    def test_AC_3_capacity_duplicate_concurrency(self):  # AC-3
        """AC-3: capacity duplicate concurrency."""
        with ThreadPoolExecutor(max_workers=2) as pool:
            def attempt(u):
                try:return Services(Database(self.db.url)).register(u,self.eid)
                except Problem as ex:return ex.status
            results=list(pool.map(attempt,[self.a,self.b]));self.assertEqual(sum(isinstance(r,dict) for r in results),1);self.assertIn(409,results)
        winner=self.a if isinstance(results[0],dict) else self.b; self.status(409,self.s.register,winner,self.eid);self.assertEqual(self.s.events(winner)[0]['free'],0);self.assertEqual(len(self.s.registrations(winner)),1);self.status(404,self.s.register,self.a,'missing')
        self.assertEqual(self.request('/api/events/'+self.eid+'/register','POST',token=self.ta)[0],409)
    def test_AC_4_rest_cancel_ownership(self):  # AC-4
        """AC-4: rest cancel ownership."""
        code,r,_=self.request('/api/events/'+self.eid+'/register','POST',token=self.ta);self.assertEqual(code,201);rid=r['id'];self.assertEqual(self.request('/api/registrations/'+rid,'DELETE',token=self.tb)[0],403);self.assertEqual(self.request('/api/registrations/'+rid,'DELETE')[0],401);self.assertEqual(self.request('/api/registrations/'+rid,'DELETE',token=self.ta)[0],204);self.assertEqual(self.request('/api/registrations/'+rid,'DELETE',token=self.ta)[0],404);self.assertEqual(self.s.events(self.b)[0]['free'],1)
    def test_AC_5_organizer_crud_validation(self):  # AC-5
        """AC-5: organizer crud validation."""
        self.status(403,self.s.create_event,self.a,self.data);self.status(403,self.s.create_event,self.other,self.data);self.status(404,self.s.create_event,self.org,{**self.data,'club_id':'bad'});self.status(422,self.s.create_event,self.org,{**self.data,'capacity':0});self.status(422,self.s.create_event,self.org,{**self.data,'starts_at':'not a date'});self.status(422,self.s.create_event,self.org,{**self.data,'starts_at':future(-1)});self.status(422,self.s.create_event,self.org,{**self.data,'tags':['fake']});self.status(422,self.s.create_event,self.org,{**self.data,'title':''});self.status(422,self.s.create_event,self.org,{**self.data,'starts_at':'2028-01-01T00:00:00'})
        code,d,_=self.request('/api/events','POST',{**self.data,'capacity':3},self.to);self.assertEqual(code,201);eid=d['id'];self.assertEqual(self.request('/api/organizer/events',token=self.to)[0],200);self.assertEqual(self.request('/api/organizer/events',token=self.ta)[0],403);self.assertEqual(self.request('/api/events/'+eid,'PATCH',{**self.data,'title':'Edited'},self.to)[0],200);self.assertEqual(self.request('/api/events/'+eid,'DELETE',token=self.ta)[0],403);self.status(403,self.s.delete_event,self.other,eid);self.status(404,self.s.delete_event,self.org,'bad');self.assertEqual(self.request('/api/events/'+eid,'DELETE',token=self.to)[0],204)
        self.s.update_event(self.org,self.eid,{**self.data,'capacity':2});self.s.register(self.a,self.eid);self.s.register(self.b,self.eid);self.status(409,self.s.update_event,self.org,self.eid,self.data);self.s.delete_event(self.org,self.eid);self.assertEqual(self.s.registrations(self.a),[])
    def test_AC_6_attendee_privacy(self):  # AC-6
        """AC-6: attendee privacy."""
        self.s.register(self.a,self.eid);self.assertEqual(self.request('/api/events/'+self.eid+'/attendees',token=self.to)[1],[{'name':'Member A','email':'a@example.test'}]);self.assertEqual(self.request('/api/events/'+self.eid+'/attendees',token=self.ta)[0],403);self.status(403,self.s.attendees,self.other,self.eid);self.assertNotIn('a@example.test',str(self.s.events(self.b)))
    def test_AC_7_google_verified_link_and_session(self):  # AC-7
        """AC-7: google verified link and session."""
        profile={'email':'a@example.test','email_verified':True,'sub':'google-a','name':'A'};self.status(403,self.s.google_user,{**profile,'email_verified':False});self.assertEqual(self.s.google_user(profile)['id'],self.a['id']);self.assertEqual(self.s.google_user(profile)['id'],self.a['id']);self.status(409,self.s.google_user,{**profile,'sub':'different'});self.assertEqual(self.s.login({'email':'a@example.test','password':'Password1234!'})['id'],self.a['id']);new=self.s.google_user({**profile,'email':'new@example.test','sub':'new'});self.assertEqual(new['role'],'member');self.status(401,self.s.login,{'email':'new@example.test','password':'Password1234!'})
        self.app.oauth.request=lambda url,data=None,token=None: {'access_token':'fake'} if data else profile
        code,_,headers=self.request('/auth/google');self.assertEqual(code,302);state=urllib.parse.parse_qs(urllib.parse.urlsplit(headers['Location']).query)['state'][0];self.assertIn('code_challenge_method=S256',headers['Location']);self.assertEqual(self.request('/auth/google/callback?state='+state+'&code=fake',headers={'Cookie':'oauth_state=wrong'})[2]['Location'],'/login?google_error=1');code,_,h=self.request('/auth/google/callback?state='+state+'&code=fake',headers={'Cookie':'oauth_state='+state});self.assertEqual(code,302);self.assertEqual(h['Location'],'/events');session=h.get_all('Set-Cookie')[0].split(';')[0].split('=',1)[1];self.assertEqual(self.s.session(session)['id'],self.a['id']);self.assertEqual(self.request('/auth/google/callback?state='+state+'&code=fake',headers={'Cookie':'oauth_state='+state})[2]['Location'],'/login?google_error=1');self.status(503,OAuth(self.db).begin)
        oauth=OAuth(self.db,'id','secret',request=lambda *a,**kw: (_ for _ in ()).throw(OSError()));state,_=oauth.begin();self.status(502,oauth.finish,state,state,'code')
    def test_AC_8_model_draft_success_and_fallback(self):  # AC-8
        """AC-8: model draft success and fallback."""
        before=len(self.s.own_events(self.org));good={'title':'Title','summary':'Summary','tags':['Общност']};self.assertEqual(draft(self.org,'Some description',lambda _:good)['source'],'model');self.assertEqual(draft(self.org,'Some description',lambda _:{**good,'tags':['invalid']})['source'],'fallback');self.assertEqual(draft(self.org,'Some description',lambda _:(_ for _ in ()).throw(TimeoutError()))['source'],'fallback');self.assertEqual(draft(self.org,'Some description',lambda _:None)['source'],'fallback');self.status(403,draft,self.a,'Some description');self.status(422,draft,self.org,'x');self.assertEqual(self.request('/api/model/draft','POST',{'description':'An event idea'},self.to)[1]['source'],'model');self.assertEqual(self.request('/api/model/draft','POST',{'description':'An event idea'},self.ta)[0],403);self.assertEqual(len(self.s.own_events(self.org)),before)
        with patch.dict(os.environ,{'GEMINI_API_KEY':''}):self.assertEqual(draft(self.org,'Some description')['source'],'fallback')
        from io import BytesIO
        payload={'candidates':[{'content':{'parts':[{'text':json.dumps(good)}]}}]}
        with patch.dict(os.environ,{'GEMINI_API_KEY':'fake'}),patch('urllib.request.urlopen',return_value=BytesIO(json.dumps(payload).encode())):self.assertEqual(gemini('idea'),good)
    def test_AC_9_mcp_shared_permissions(self):  # AC-9
        """AC-9: mcp shared permissions."""
        def call(name,args=None,token=self.ta):
            return mcp.MCP(self.s,token,lambda _: {'title':'t','summary':'s','tags':['Общност']}).handle({'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':name,'arguments':args or {}}})
        srv=mcp.MCP(self.s,self.ta);self.assertEqual(srv.handle({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05'}})['result']['protocolVersion'],'2024-11-05');self.assertIsNone(srv.handle({'jsonrpc':'2.0','method':'notifications/initialized'}));self.assertEqual(len(srv.handle({'jsonrpc':'2.0','id':2,'method':'tools/list'})['result']['tools']),7);self.assertIn('Lecture 5',call('find_lecture',{'number':5})['result']['content'][0]['text']);self.assertTrue(call('find_lecture',{'number':99})['result']['isError']);self.assertFalse(call('list_lectures')['result']['isError']);self.assertFalse(call('upcoming_events')['result']['isError']);self.assertTrue(call('upcoming_events',token='')['result']['isError']);self.assertEqual(call('bad')['error']['code'],-32602);self.assertEqual(call('find_lecture',{'number':'5'})['error']['code'],-32602);self.assertEqual(srv.handle({'jsonrpc':'2.0','id':4,'method':'nope'})['error']['code'],-32601);self.assertEqual(srv.handle([])['error']['code'],-32600);self.assertEqual(srv.handle({'jsonrpc':'2.0','id':4,'method':'ping'})['result'],{});self.assertEqual(srv.handle({'jsonrpc':'2.0','id':4,'method':'ping','params':[]})['error']['code'],-32602)
        r=call('register',{'event_id':self.eid});rid=json.loads(r['result']['content'][0]['text'])['id'];self.assertTrue(call('register',{'event_id':self.eid})['result']['isError']);self.assertFalse(call('my_registrations')['result']['isError']);self.assertTrue(call('cancel_registration',{'registration_id':rid},self.tb)['result']['isError']);self.assertFalse(call('cancel_registration',{'registration_id':rid})['result']['isError']);self.assertFalse(call('draft_event',{'description':'Some description'},self.to)['result']['isError']);self.assertTrue(call('draft_event',{'description':'Some description'})['result']['isError'])
    def test_AC_10_security_and_failures(self):  # AC-10
        """AC-10: security and failures."""
        self.assertEqual(self.request('/api/events/'+self.eid+'/register','POST',token=self.ta,headers={'Origin':'https://evil.example'})[0],403);self.assertEqual(self.request('/api/events/'+self.eid+'/register','POST',token=self.ta,headers={'X-ClubEvents':'0'})[0],403);self.assertEqual(self.request('/api/events/'+self.eid+'/register','POST',token=self.ta,headers={'Sec-Fetch-Site':'cross-site'})[0],403);self.assertEqual(self.request('/missing')[0],404);self.assertEqual(self.request('/api/login','POST',[])[0],422);self.assertEqual(self.request('/api/login','POST')[0],413);self.assertEqual(self.request('/api/me',token='invalid')[1]['user'],None);self.assertIn("default-src 'self'",self.request('/events')[2]['Content-Security-Policy']);self.assertEqual(self.request('/app.js')[0],200);self.assertEqual(self.request('/style.css')[0],200)
        with self.db.transaction() as q:q.run('UPDATE sessions SET expires_at=? WHERE token_hash=?',(int(time.time())-1,digest(self.ta)))
        self.assertIsNone(self.s.session(self.ta));self.app.throttle('test',1);self.status(429,self.app.throttle,'test',1)
        with patch.object(self.app.db,'transaction',side_effect=OSError()):self.assertEqual(self.request('/health')[0],503);self.assertEqual(self.request('/api/events',token=self.tb)[0],500)
    def test_AC_11_seed_and_config(self):  # AC-11
        """AC-11: seed and config."""
        with tempfile.TemporaryDirectory() as tmp:
            db=Database(str(Path(tmp)/'seed.db'));db.migrate();db.migrate();s=Services(db);seed(s);seed(s);user=s.login({'email':'student@example.test','password':'DemoOnly2026!'});self.assertEqual(len(s.events(user)),4)
        with patch.dict(os.environ,{'APP_ENV':'production','DATABASE_URL':'local','BASE_URL':'http://localhost'}):
            with self.assertRaises(RuntimeError):config()
        with patch.dict(os.environ,{'APP_ENV':'development','DATABASE_URL':self.path,'BASE_URL':'http://localhost:3000','PORT':'3000'}):self.assertEqual(config()['port'],3000)

    def test_AC_12_events_require_sign_in(self):  # AC-12
        """AC-12: the event listing API sends no event data to a guest."""
        code, result, _ = self.request('/api/events')
        self.assertEqual(code, 401)
        self.assertTrue(result['message'])
        self.assertNotIn(self.data['title'], json.dumps(result))

    def test_AC_13_seeded_events_after_sign_in(self):  # AC-13
        """AC-13: the demo member signs in and lists the events seeded in the database."""
        self.s.delete_event(self.org, self.eid)
        seed(self.s)
        credentials = {'email': 'student@example.test', 'password': 'DemoOnly2026!'}
        code, _, headers = self.request('/api/login', 'POST', credentials)
        self.assertEqual(code, 200)
        token = headers['Set-Cookie'].split(';', 1)[0].split('=', 1)[1]

        code, events, _ = self.request('/api/events', token=token)
        self.assertEqual(code, 200)
        self.assertEqual(len(events), 4)
        seeded = next(event for event in events if event['title'] == 'Вечер на уеб разработката')
        self.assertEqual(seeded['location'], 'ТУ – София, зала 1153')
        self.assertEqual(seeded['free'], 24)
        for event in events:
            self.assertTrue(event['title'])
            self.assertTrue(event['location'])
            self.assertGreaterEqual(event['free'], 0)
            self.assertLessEqual(event['free'], event['capacity'])
            self.assertGreater(datetime.fromisoformat(event['starts_at']), datetime.now(timezone.utc))

    def test_AC_14_reload_reflects_deleted_event(self):  # AC-14
        """AC-14: the next read no longer includes a deleted event."""
        code, before, _ = self.request('/api/events', token=self.ta)
        self.assertEqual(code, 200)
        self.assertIn(self.eid, [event['id'] for event in before])

        code, _, _ = self.request('/api/events/' + self.eid, 'DELETE', token=self.to)
        self.assertEqual(code, 204)

        code, after, _ = self.request('/api/events', token=self.ta)
        self.assertEqual(code, 200)
        self.assertNotIn(self.eid, [event['id'] for event in after])

# unittest accepts dynamically named attributes; retain the exact AC identifier in output.
for method_name in list(vars(Project)):
    if method_name.startswith('test_'):
        number=int(method_name.removeprefix('test_').removeprefix('AC_').split('_',1)[0]); method=getattr(Project,method_name)
        setattr(Project,method_name+' [AC-'+str(number)+']',method); delattr(Project,method_name)
if __name__=='__main__':unittest.main()
