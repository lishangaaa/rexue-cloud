"""HTTP 登录 / 选服接口（实测 2026-12-23）。

流程：
    1) GET /loginquick?uid=...&access_code=...   → 返回 accid / login_ticket / valid_time / server_list 等
    2) GET /select?accid=...&serverID=...        → {"result":0}
    3) 再用 accid + valid_time + login_ticket 去 socket(9001) 登录

access_code：壳层账号登录后写进 shared_prefs/rexue_shell.xml 的 "token"。
"""
import json
import urllib.parse
import urllib.request


class HttpApi:
    def __init__(self, host='110.42.5.38', port=12380):
        self.base = 'http://%s:%d' % (host, port)

    def _get(self, path, timeout=15):
        req = urllib.request.Request(self.base + path, headers={
            'Accept': '*/*', 'Accept-Encoding': 'identity'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        return json.loads(raw.decode('utf-8', 'replace'))

    def login_quick(self, uid, access_code, devid, qdevid,
                    client_version='9.9.90', version='9.9.8', accounttype=0):
        q = urllib.parse.urlencode({
            'uid': uid,
            'access_code': access_code,
            'accounttype': str(accounttype),
            'client_version': client_version,
            'devid': devid,
            'version': version,
            'qdevid': qdevid,
        })
        return self._get('/loginquick?' + q)

    def select(self, accid, server_id):
        return self._get('/select?accid=%d&serverID=%d' % (int(accid), int(server_id)))
