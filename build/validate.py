"""Check data/wrapped.json before building. Errors are written for the AI agent that filled the file:
each one names the field, what is wrong, and an example of a correct value."""
import json, os, re, sys, datetime as dt


class Bad(Exception):
    pass


def _date(v, field):
    try:
        return dt.date.fromisoformat(str(v)[:10])
    except ValueError:
        raise Bad(f'{field}: "{v}" is not a date. Example: "2026-03-01"')


def load_and_check(path, root):
    if not os.path.exists(path):
        sys.exit(f'Missing {path}. Copy data/example.json to data/wrapped.json and fill it from the user history (see SKILL.md).')
    try:
        D = json.load(open(path, encoding='utf-8'))
    except json.JSONDecodeError as e:
        sys.exit(f'{path} is not valid JSON: {e}')
    errs = []

    def chk(fn):
        try:
            fn()
        except Bad as e:
            errs.append(str(e))
        except (KeyError, TypeError, ValueError) as e:
            errs.append(f'{fn.__name__}: missing or wrong type ({e!r}). See data/example.json')

    def base():
        if D.get('lang') not in ('id', 'en'):
            raise Bad('lang: must be "id" or "en"')
        if D.get('source') not in ('history', 'export', 'self'):
            raise Bad('source: must be "history", "export" or "self" (self = numbers the user estimated in chat)')
        ai = D.get('ai') or {}
        if not str(ai.get('name', '')).strip():
            raise Bad('ai.name: the assistant name shown in the video. Example: "Claude", "ChatGPT", "Gemini"')
        if len(ai['name']) > 18:
            raise Bad(f'ai.name: "{ai["name"]}" is too long for the title (max 18 characters)')
        if ai.get('accent') and not re.fullmatch(r'#[0-9A-Fa-f]{6}', ai['accent']):
            raise Bad('ai.accent: hex colour like "#D97757", or leave it out')
        if ai.get('logo'):
            p = os.path.join(root, ai['logo'])
            if not os.path.isfile(p):
                raise Bad(f'ai.logo: file {ai["logo"]} not found. Save the image from chat into assets/user/ first')
            if not p.lower().endswith(('.svg', '.png', '.jpg', '.jpeg', '.webp')):
                raise Bad('ai.logo: use .svg, .png, .jpg or .webp')

    def period():
        p = D['period']
        a, b = _date(p['from'], 'period.from'), _date(p['to'], 'period.to')
        if b < a:
            raise Bad('period: "to" is before "from"')
        if not isinstance(p.get('days'), int) or p['days'] < 1:
            raise Bad('period.days: whole number of days, at least 1. Example: 41')

    def counts():
        if not isinstance(D.get('messages'), int) or D['messages'] < 1:
            raise Bad('messages: total messages the user typed, a whole number. Example: 886')
        for k in ('sessions', 'actions', 'memory_notes'):
            if D.get(k) is not None and (not isinstance(D[k], int) or D[k] < 0):
                raise Bad(f'{k}: whole number or null')

    def first():
        fm = D.get('first_message')
        if fm:
            if not fm.get('text') or len(fm['text']) > 24:
                raise Bad('first_message.text: 1 to 24 characters (shorten it). Example: "halo"')
            dt.datetime.fromisoformat(fm['when'])

    def lists():
        for k, f in (('top_tools', 'name'), ('top_words', 'word')):
            xs = D.get(k) or []
            if len(xs) > 5:
                raise Bad(f'{k}: at most 5 items')
            for x in xs:
                if not str(x.get(f, '')).strip() or not isinstance(x.get('count'), int):
                    raise Bad(f'{k}: every item needs "{f}" and a whole-number "count"')
            if [x['count'] for x in xs] != sorted([x['count'] for x in xs], reverse=True):
                raise Bad(f'{k}: sort from biggest count to smallest')

    def duel():
        w = D.get('word_duel')
        if w:
            if w['a']['count'] <= w['b']['count']:
                raise Bad('word_duel: "a" must be the word used MORE, "b" the one used less')
            if len(w['a']['word']) > 14 or len(w['b']['word']) > 10:
                raise Bad('word_duel: words too long (a max 14, b max 10 characters)')

    def hours():
        h = D.get('hours')
        if h is not None and (len(h) != 24 or not all(isinstance(x, int) and x >= 0 for x in h)):
            raise Bad('hours: 24 whole numbers, messages per hour of day from 00 to 23 (local time)')

    def night():
        n = D.get('night')
        if n:
            for k in ('from', 'to'):
                if not re.fullmatch(r'\d\d:\d\d', n[k]):
                    raise Bad(f'night.{k}: time like "00:00"')
            if not isinstance(n['messages'], int):
                raise Bad('night.messages: whole number')
        r = D.get('record_day')
        if r:
            _date(r['date'], 'record_day.date')
            if not isinstance(r['messages'], int):
                raise Bad('record_day.messages: whole number')

    def projects():
        ps = D.get('projects') or []
        if len(ps) > 5:
            raise Bad('projects: at most 5')
        for p in ps:
            if not p.get('name') or not p.get('kind') or not isinstance(p.get('count'), int):
                raise Bad('projects: every item needs "name", "kind" (app, bot, video...) and whole-number "count"')
        if D.get('projects_unit') not in (None, 'steps', 'messages'):
            raise Bad('projects_unit: "steps" or "messages"')

    def persona():
        p = D['persona']
        if not p.get('title') or len(p['title']) > 22:
            raise Bad('persona.title: 2 or 3 words, max 22 characters. Example: "Night Shift Foreman"')
        if len(p.get('chips') or []) > 3:
            raise Bad('persona.chips: at most 3 short tags')

    def quote():
        q = D.get('quote')
        if q:
            if not q.get('approved_by_user'):
                raise Bad('quote: the user has not approved the paraphrase. Ask them in chat, or set "quote": null')
            if len(q['paraphrase']) > 60:
                raise Bad('quote.paraphrase: max 60 characters. Paraphrase, never paste the raw message')

    for fn in (base, period, counts, first, lists, duel, hours, night, projects, persona, quote):
        chk(fn)
    if errs:
        sys.exit('data/wrapped.json needs fixing:\n- ' + '\n- '.join(errs))
    return D


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    load_and_check(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, 'data/wrapped.json'), root)
    print('ok')
