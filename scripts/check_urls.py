import urllib.request
urls = [
    'http://127.0.0.1:8000/',
    'http://127.0.0.1:8000/accounts/register/',
    'http://127.0.0.1:8000/dashboard/',
    'http://127.0.0.1:8000/admin/',
]
for u in urls:
    try:
        r = urllib.request.urlopen(u, timeout=5)
        print(u, r.getcode())
    except Exception as e:
        print(u, 'ERROR:', type(e).__name__, e)
