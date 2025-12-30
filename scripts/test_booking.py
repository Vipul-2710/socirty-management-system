from urllib import request, parse
import http.cookiejar as cookiejar
import re
from datetime import datetime, timedelta

BASE = 'http://127.0.0.1:8000'
BOOK_URL = BASE + '/resident/facility/book/'

cj = cookiejar.CookieJar()
opener = request.build_opener(request.HTTPCookieProcessor(cj))
opener.addheaders = [('User-Agent', 'test-script')]

def get(url):
    with opener.open(url) as r:
        return r.read().decode('utf-8')

html = get(BOOK_URL)
print('Fetched booking page, length', len(html))

m = re.search(r'name=["\']csrfmiddlewaretoken["\']\s+value=["\']([^"\']+)["\']', html)
if not m:
    print('CSRF not found')
    raise SystemExit(1)
csrf = m.group(1)
print('CSRF token:', csrf[:8] + '...')

mf = re.search(r'<select[^>]*name=["\']facility["\'][^>]*>.*?<option[^>]*value=["\']([^"\']+)["\']', html, re.S)
facility_val = mf.group(1) if mf else ''
print('Facility id:', facility_val)

now = datetime.now()
start = (now + timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M')
end = (now + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M')

data = {
    'csrfmiddlewaretoken': csrf,
    'facility': facility_val,
    'start_time': start,
    'end_time': end,
    'reason': 'Automated test booking',
    'details': 'Test via script',
    'attendees': '5',
}

payload = parse.urlencode(data).encode()
req = request.Request(BOOK_URL, data=payload, headers={'Referer': BOOK_URL})
resp = opener.open(req)
code = resp.getcode()
print('POST response code:', code)
final = resp.geturl()
print('Final URL:', final)
body = resp.read().decode('utf-8')
print('Response length:', len(body))
