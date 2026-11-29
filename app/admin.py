"""Trusted operator tools. Not exposed as public API."""
import argparse, getpass
from datetime import datetime, timezone, timedelta
from .db import Database
from .repository import Repository
from .config import config
from .services import Services, Problem, uid, password_hash, email_value, text

def provision(s, email, name, password, role, club=None):
    email = email_value(email)
    name = text(name, 'Име', 80)
    password = text(password, 'Парола', 128, 10)
    with s.db.transaction() as q:
        Repository(q).lock_identity()
        if Repository(q).user_by_email(email):
            raise Problem(409, 'Акаунтът вече съществува.')
        user = {'id': uid(), 'email': email, 'name': name, 'role': role}
        Repository(q).insert_user(user, password_hash(password))
        if role == 'organizer':
            Repository(q).insert_club(uid(), club or name, 'Студентски клуб', user['id'])
        return user

def seed(s):
    accounts = [('organizer@example.test', 'Мира Георгиева', 'organizer', 'Технологичен клуб'), ('student@example.test', 'Алекс Петров', 'member', None), ('second@example.test', 'Никола Иванов', 'member', None), ('culture@example.test', 'Елена Стоянова', 'organizer', 'Клуб Култура')]
    for email, name, role, club in accounts:
        with s.db.transaction() as q:
            exists = Repository(q).user_by_email(email)
        if not exists:
            provision(s, email, name, 'DemoOnly2026!', role, club)
    with s.db.transaction() as q:
        org = Repository(q).user_by_email('organizer@example.test')
        culture = Repository(q).user_by_email('culture@example.test')
        member = Repository(q).user_by_email('second@example.test')
        count = Repository(q).event_count()
    if count:
        return
    for user, title, summary, location, days, cap, tags in [(org, 'Вечер на уеб разработката', 'Практическа среща за изграждане на първи уеб приложения.', 'ТУ – София, зала 1153', 2, 24, ['Технологии']), (org, 'Кариерен старт: CV работилница', 'Подготвяме автобиографии и обсъждаме първи стаж.', 'Библиотека, учебна зала', 4, 12, ['Кариерно развитие']), (culture, 'Кино и разговор', 'Прожекция и дискусия за студентското кино.', 'Студентски дом', 7, 1, ['Култура']), (culture, 'Доброволци за зеления кампус', 'Съвместна инициатива за по-чист университет.', 'Централен вход на ТУ', 10, 30, ['Доброволчество', 'Общност'])]:
        club = next((c for c in s.clubs(user) if c['owner_id'] == user['id']))
        dt = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
        eid = s.create_event(user, {'club_id': club['id'], 'title': title, 'summary': summary, 'location': location, 'starts_at': dt, 'capacity': cap, 'tags': tags})['id']
        if cap == 1:
            s.register(member, eid)

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('seed')
    create = sub.add_parser('create-user')
    create.add_argument('--email', required=True)
    create.add_argument('--name', required=True)
    create.add_argument('--role', choices=['member', 'organizer'], default='member')
    create.add_argument('--club')
    token = sub.add_parser('token')
    token.add_argument('--email', required=True)
    sub.add_parser('migrate')
    a = parser.parse_args()
    settings = config()
    db = Database(settings['db'])
    db.migrate()
    s = Services(db)
    if a.cmd == 'seed':
        if settings['production'] or db.pg:
            parser.error('Demo seed is restricted to local SQLite. Provision individual accounts.')
        seed(s)
        print('Demo data ready.')
    elif a.cmd == 'create-user':
        provision(s, a.email, a.name, getpass.getpass('Password: '), a.role, a.club)
        print('User created.')
    elif a.cmd == 'token':
        print(s.issue(s.login({'email': a.email, 'password': getpass.getpass('Password: ')})))
    else:
        print('Migrations applied.')
if __name__ == '__main__':
    main()
