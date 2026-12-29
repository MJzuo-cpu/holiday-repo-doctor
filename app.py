import os, json, html, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

# Holiday Repo Doctor: runs on a Fly.io Sprite.
# GitHub access goes through the Sprites GitHub connector gateway
# (credentials stay outside the Sprite); falls back to the public
# GitHub API for public repos. No paid model / BYOK required.
GATEWAY = os.environ.get('SPRITES_GITHUB_GATEWAY', 'https://api.github.com')
DEFAULT_REPO = os.environ.get('DEMO_REPO', 'MJzuo-cpu/holiday-repo-doctor')

def gh(path):
    req = urllib.request.Request(GATEWAY + path, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'holiday-repo-doctor'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())

def triage(repo):
    items = gh('/repos/%s/issues?state=open&per_page=50&sort=updated&direction=asc' % repo)
    now = datetime.now(timezone.utc)
    scored = []
    for it in items:
        upd = datetime.fromisoformat(it['updated_at'].replace('Z', '+00:00'))
        stale = (now - upd).days
        labels = [l['name'] for l in it.get('labels', [])]
        score = stale + it.get('comments', 0) * 2 + (30 if 'bug' in labels else 0) + (20 if 'pull_request' in it else 0)
        kind = 'PR' if 'pull_request' in it else 'Issue'
        draft = 'Thanks for your patience over the holidays! We are triaging this %s now and will update shortly.' % kind.lower()
        scored.append((score, stale, kind, it['number'], it['title'], it['html_url'], labels, draft))
    return sorted(scored, reverse=True)

PAGE = '''<!doctype html><html><head><meta charset=utf-8><title>Holiday Repo Doctor</title>
<style>body{font-family:system-ui;max-width:820px;margin:40px auto;padding:0 16px}li{margin:14px 0}.s{color:#b00;font-weight:700}code{background:#eee;padding:2px 6px}</style></head>
<body><h1>Holiday Repo Doctor</h1>
<p>A personal agent running on a <b>Fly.io Sprite</b>, using the <b>GitHub Sprites connector</b> to triage stale issues and PRs so maintainers can clear their holiday backlog in minutes. Built for Fly.io Hack-mas 2026.</p>
<form><label>Public repo <input name=repo value="%s" size=36></label> <button>Diagnose</button></form>
<h2>Triage report for %s</h2>%s
<p><small>Scoring: staleness + comments + bug/PR weight. Reply drafts are copy-ready.</small></p></body></html>'''

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        repo = q.get('repo', [DEFAULT_REPO])[0]
        try:
            rows = triage(repo)
            body = '<ol>' + ''.join('<li><span class=s>%d</span> [%s #%d] <a href="%s">%s</a> - %d days stale, labels: %s<br><code>%s</code></li>' % (s, k, n, u, html.escape(t), d, ', '.join(l) or 'none', html.escape(dr)) for s, d, k, n, t, u, l, dr in rows) + '</ol>' if rows else '<p>All clear - no open issues or PRs. Happy holidays!</p>'
        except Exception as e:
            body = '<p>Could not read repo: %s</p>' % html.escape(str(e))
        data = (PAGE % (html.escape(repo), html.escape(repo), body)).encode()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

if __name__ == '__main__':
    HTTPServer(('0.0.0.0', int(os.environ.get('PORT', '8080'))), H).serve_forever()
