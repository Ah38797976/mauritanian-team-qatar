# اختبار ترتيب النتيجة في بطاقة المباراة بالموقع العام: الرقم الأقرب لكل فريق هو أهدافه (الفريق الأول من اليمين)، في مباراة على أرضنا وخارجها.
import json, sys
from playwright.sync_api import sync_playwright
B = 'http://127.0.0.1:8793'; res = []
def ck(n, c, i=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ('' if c else ' | ' + str(i)))
SITE = {'team': {'name': 'فريق الجالية الموريتانية', 'city': 'الدوحة', 'color': '#0b6b3a'}, 'about': '', 'announcement': '', 'sections': {'matches': True},
        'matches': [{'opp': 'غامبيا', 'date': '2026-11-27', 'home': True, 'played': True, 'us': 2, 'them': 1, 'time': '21:30'},
                    {'opp': 'السنغال', 'date': '2026-11-20', 'home': False, 'played': True, 'us': 1, 'them': 3, 'time': '20:00'}]}
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_context(**p.devices['iPhone 13']).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/rest/v1/rpc/rpc_public_site', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(SITE)))
    for f in ('rpc_public_developer', 'rpc_public_gallery', 'rpc_public_training', 'rpc_public_notices'): pg.route('**/rest/v1/rpc/' + f, lambda r: r.fulfill(status=200, content_type='application/json', body='null'))
    pg.route('**/rest/v1/rpc/rpc_push_*', lambda r: r.fulfill(status=200, content_type='application/json', body='""'))
    pg.goto(B + '/index.html#s-matches'); pg.wait_for_timeout(1800)
    rows = pg.evaluate("""() => [...document.querySelectorAll('.card.m')].map(c => {
      const bs = [...c.querySelectorAll('.sc b')].map(b => ({t: b.textContent.trim(), x: b.getBoundingClientRect().left}));
      const tms = [...c.querySelectorAll('.tmw')].map(t => ({t: t.textContent.trim(), x: t.getBoundingClientRect().left}));
      bs.sort((a, b) => b.x - a.x); tms.sort((a, b) => b.x - a.x);
      return {rightNum: bs[0].t, leftNum: bs[1].t, rightTeam: tms[0].t, leftTeam: tms[1].t};
    })""")
    # الأحدث أولًا: [غامبيا (على أرضنا) 2-1] ثم [السنغال (خارج) 1-3]
    g = next(r for r in rows if 'غامبيا' in r['leftTeam'] + r['rightTeam']); s = next(r for r in rows if 'السنغال' in r['leftTeam'] + r['rightTeam'])
    ck('على أرضنا: فريقنا (يمين) أهدافه 2 والخصم (يسار) 1', 'الجالية' in g['rightTeam'] and g['rightNum'] == '2' and 'غامبيا' in g['leftTeam'] and g['leftNum'] == '1', g)
    ck('خارج أرضنا: الخصم (يمين) 3 وفريقنا (يسار) 1', 'السنغال' in s['rightTeam'] and s['rightNum'] == '3' and 'الجالية' in s['leftTeam'] and s['leftNum'] == '1', s)
    ck('لا أخطاء JS', not errs, errs)
    br.close()
print('%d/%d' % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
