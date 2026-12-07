'use strict';
const $ = (selector, root=document) => root.querySelector(selector);
const app = $('#app');
const tags = ['Технологии','Кариерно развитие','Култура','Спорт','Доброволчество','Общност'];
let user, google, editId=null;
function node(tag, text, cls) {
  const el=document.createElement(tag);
  if(text!==undefined) el.textContent=text;
  if(cls) el.className=cls;
  return el;
}
function message(id, text, type='') {
  const el=$('#'+id);
  if(el){
    el.textContent=text;
    el.className='message '+type;
  }
}
async function api(path, method='GET', data) {
  const options={
    method,headers:{
      'X-ClubEvents':'1'
    },credentials:'same-origin'
  };
  if(data!==undefined){
    options.headers['Content-Type']='application/json';
    options.body=JSON.stringify(data);
  } const res=await fetch(path,options);
  if(res.status===204)return null;
  let result;
  try { result=await res.json(); } catch { throw new Error("Сървърът не върна очакван отговор. Опитайте отново."); }
  if(!res.ok)throw new Error(result.message||'Заявката не успя.');
  return result;
}
function view(name){
  app.replaceChildren($('#'+name+'-template').content.cloneNode(true));
}
function button(label, action, cls='primary'){
  const b=node('button',label,cls);
  b.type='button';
  b.addEventListener('click',async()=>{
    b.disabled=true;
    try{
      await action();
    }catch(e){
      message('status',e.message,'error');
    }finally{
      b.disabled=false;
    }
  });
  return b;
}
function date(value){
  return new Intl.DateTimeFormat('bg-BG',{
    dateStyle:'medium',timeStyle:'short'
  }).format(new Date(value));
}
function empty(text){
  return node('p',text,'empty');
}
function resultState(text,type=''){
  message('status',text,type);
  $('#results')?.setAttribute('aria-busy','false');
}
function eventCard(e, actions){
  const card=node('article',undefined,'event-card');
  card.append(node('span',e.club_name,'club'),node('h2',e.title),node('p',date(e.starts_at)+' · '+e.location,'muted'),node('p',e.summary));
  const tagBox=node('div',undefined,'tags');
  for(const t of e.tags)tagBox.append(node('span',t));
  card.append(tagBox);
  const status=node('div',undefined,'status-row');
  status.append(node('strong',e.free===0?'Няма свободни места':`${e.free} от ${e.capacity} свободни`),node('span',`${e.registered} записани`,'muted small'));
  const meter=node('progress',undefined,'capacity');
  meter.max=e.capacity;
  meter.value=e.registered;
  meter.setAttribute('aria-label','Заети места');
  card.append(status,meter);
  const box=node('div',undefined,'actions');
  actions(box,card);
  card.append(box);
  return card;
}
function login(){
  view('login');
  message('login-status','Въведете имейл и парола.');
  if(!google){
    $('#google').hidden=true;
    $('#google-info').textContent='Google входът не е настроен в тази среда.';
  }if(new URLSearchParams(location.search).has('google_error'))message('login-status','Google входът не успя. Опитайте отново.','error');
  $('#login').addEventListener('submit',async ev=>{
    ev.preventDefault();
    const b=$('button',ev.target);
    b.disabled=true;
    ev.target.setAttribute('aria-busy','true');
    message('login-status','Влизане…');
    try{
      await api('/api/login','POST',Object.fromEntries(new FormData(ev.target)));
      message('login-status','Успешен вход.','success');
      location.assign('/events');
    }catch(e){
      message('login-status',e.message,'error');
    }finally{
      ev.target.setAttribute('aria-busy','false');
      b.disabled=false;
    }
  });
}
async function events(){
  view('events');
  let items=[];
  const results=$('#results');
  function draw(){
    const term=$('#search').value.trim().toLocaleLowerCase('bg');
    const filtered=items.filter(e=>[e.title,e.club_name,e.summary,...e.tags].join(' ').toLocaleLowerCase('bg').includes(term)&&($('#availability').value==='all'||e.free>0));
    results.replaceChildren();
    if(!filtered.length)results.append(empty('Няма събития, които отговарят на условията.'));
    for(const e of filtered)results.append(eventCard(e,box=>{
      if(e.registration_id)box.append(button('Отмени записването',async()=>{
        await api('/api/registrations/'+e.registration_id,'DELETE');
        await refresh('Записването е отменено.');
      },'secondary'));
      else{
        const b=button('Запиши се',async()=>{
          await api('/api/events/'+e.id+'/register','POST');
          await refresh('Успешно записване!');
        });
        b.disabled=e.free===0;
        box.append(b);
      }
    }));
  } async function refresh(success){
    results.setAttribute('aria-busy','true');
    message('status','Зареждане на събития…');
    try{
      items=await api('/api/events');
      draw();
      resultState(success||`${items.length} предстоящи събития`,success?'success':'');
      if(success){
        $('#status').tabIndex=-1;
        $('#status').focus();
      }
    }catch(e){
      results.replaceChildren(button('Опитай отново',()=>refresh(),'secondary'));
      resultState(e.message,'error');
    }
  }$('#search').addEventListener('input',draw);
  $('#availability').addEventListener('change',draw);
  await refresh();
}
async function registrations(){
  view('registrations');
  const results=$('#results');
  async function refresh(success){
    results.setAttribute('aria-busy','true');
    message('status','Зареждане…');
    try{
      const items=await api('/api/registrations');
      results.replaceChildren();
      if(!items.length)results.append(empty('Все още нямате записвания. Разгледайте предстоящите събития.'));
      for(const r of items){
        const card=node('article',undefined,'event-card');
        card.append(node('span',r.club_name,'club'),node('h2',r.title),node('p',date(r.starts_at)+' · '+r.location),button('Отмени записването',async()=>{
          await api('/api/registrations/'+r.id,'DELETE');
          await refresh('Записването е отменено.');
        },'secondary'));
        results.append(card);
      }resultState(success||`${items.length} записвания`,success?'success':'');
      if(success){
        $('#status').tabIndex=-1;
        $('#status').focus();
      }
    }catch(e){
      results.replaceChildren(button('Опитай отново',()=>refresh(),'secondary'));
      resultState(e.message,'error');
    }
  }await refresh();
}
async function organizer(){
  view('organizer');
  const form=$('#event-form'),results=$('#results');
  let clubList=[];
  for(const t of tags){
    const label=node('label');
    const input=node('input');
    input.type='checkbox';
    input.name='tags';
    input.value=t;
    label.append(input,document.createTextNode(t));
    $('#tags').append(label);
  }function fillTags(values){
    for(const input of form.querySelectorAll('[name=tags]'))input.checked=values.includes(input.value);
  }function localDate(value){
    const d=new Date(value);
    return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16);
  }function reset(){
    form.reset();
    editId=null;
    form.elements.club_id.disabled=false;
    $('#form-title').textContent='Ново събитие';
    message('form-status','');
    message('ai-status','');
  }$('#reset-form').onclick=reset;
  function edit(e){
    editId=e.id;
    $('#form-title').textContent='Редакция на събитие';
    for(const key of ['club_id','title','summary','location','capacity'])form.elements[key].value=e[key];
    form.elements.club_id.disabled=true;
    form.elements.starts_at.value=localDate(e.starts_at);
    fillTags(e.tags);
    form.elements.title.focus();
    message('form-status','Редактирате: '+e.title);
  }async function refresh(success){
    results.setAttribute('aria-busy','true');
    message('status','Зареждане…');
    try{
      const [clubs,items]=await Promise.all([api('/api/clubs'),api('/api/organizer/events')]);
      clubList=clubs.filter(c=>c.owner_id===user.id);
      const select=form.elements.club_id;
      const old=select.value;
      select.replaceChildren();
      for(const c of clubList){
        const opt=node('option',c.name);
        opt.value=c.id;
        select.append(opt);
      }if(old)select.value=old;
      if(!select.value&&clubList.length)select.value=clubList[0].id;
      results.replaceChildren();
      if(!items.length)results.append(empty('Нямате създадени събития. Използвайте формата.'));
      for(const e of items)results.append(eventCard(e,(box,card)=>{
        box.append(button('Редактирай',()=>edit(e),'secondary'),button('Участници',async()=>{
          const list=await api('/api/events/'+e.id+'/attendees');
          card.querySelector('.attendees')?.remove();
          const section=node('div',undefined,'attendees');
          section.append(node('h3','Записани участници'));
          if(!list.length)section.append(node('p','Няма участници.'));
          else{
            const ul=node('ul');
            for(const a of list)ul.append(node('li',a.name+' · '+a.email));
            section.append(ul);
          }card.append(section);
        },'secondary'),button('Изтрий',async()=>{
          if(!confirm('Да се изтрие събитието и всички записвания за него?'))return;
          await api('/api/events/'+e.id,'DELETE');
          if(editId===e.id)reset();
          await refresh('Събитието е изтрито.');
        },'danger'));
      }));
      resultState(success||`${items.length} събития`,success?'success':'');
    }catch(e){
      results.replaceChildren(button('Опитай отново',()=>refresh(),'secondary'));
      resultState(e.message,'error');
    }
  }$('#draft').onclick=async()=>{
    const b=$('#draft');
    b.disabled=true;
    message('ai-status','Генериране на предложение…');
    try{
      const d=await api('/api/model/draft','POST',{
        description:$('#idea').value
      });
      form.elements.title.value=d.title;
      form.elements.summary.value=d.summary;
      fillTags(d.tags);
      message('ai-status',d.message,d.source==='model'?'success':'error');
    }catch(e){
      message('ai-status',e.message,'error');
    }finally{
      b.disabled=false;
    }
  };
  form.addEventListener('submit',async ev=>{
    ev.preventDefault();
    const b=$('button[type=submit]',form);
    b.disabled=true;
    message('form-status','Записване…');
    try{
      const data=Object.fromEntries(new FormData(form));
      data.club_id=form.elements.club_id.value;
      data.capacity=Number(data.capacity);
      data.starts_at=new Date(data.starts_at).toISOString();
      data.tags=new FormData(form).getAll('tags');
      await api(editId?'/api/events/'+editId:'/api/events',editId?'PATCH':'POST',data);
      reset();
      message('form-status','Събитието е запазено.','success');
      await refresh();
    }catch(e){
      message('form-status',e.message,'error');
    }finally{
      b.disabled=false;
    }
  });
  await refresh();
}
async function start(){
  try{
    const me=await api('/api/me');
    user=me.user;
    google=me.google;
    const path=location.pathname;
    if(!user){
      if(path!='/login'){
        location.replace('/login');
        return;
      }login();
      return;
    }$('#nav').hidden=false;
    $('#org-link').hidden=user.role!=='organizer';
    for(const a of document.querySelectorAll('nav a'))if(a.getAttribute('href')===path)a.setAttribute('aria-current','page');
    $('#logout').onclick=async()=>{
      try{
        await api('/api/logout','POST');
        location.assign('/login');
      }catch(e){
        app.prepend(node('p',e.message,'message error'));
      }
    };
    if(path==='/registrations')await registrations();
    else if(path==='/organizer'&&user.role==='organizer')await organizer();
    else if(path==='/events')await events();
    else location.replace('/events');
  }catch(e){
    app.replaceChildren(node('p','Неуспешно зареждане: '+e.message,'message error'),button('Опитай отново',start,'secondary'));
  }
}
start();
