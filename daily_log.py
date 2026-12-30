"""Reserve the game day's log before sending any login request."""
import base64
from datetime import timedelta

import requests


def game_day(now):
    # Daily rollover at 04:00 JST (03:00 UTC+8).
    return (now - timedelta(hours=3)).strftime('%Y/%m/%d.log')


class DailyLog:
    def __init__(self, owner, token, now):
        self.path = game_day(now)
        self.url = f'https://api.github.com/repos/{owner}/FGODailyBonusLog/contents/{self.path}'
        self.headers = {'Authorization': 'Bearer ' + token,
                        'Accept': 'application/vnd.github+json'}
        self.sha = None

    def already_done(self):
        response = requests.get(self.url, params={'ref': 'main'}, headers=self.headers,
                                timeout=15, allow_redirects=False)
        if response.status_code == 404:
            return False
        if response.status_code != 200:
            raise RuntimeError(f'Cannot check daily log (HTTP {response.status_code})')
        data = response.json()
        content = base64.b64decode(data['content']).decode('utf-8')
        if '签到结果待确认' in content or '登陆天数:' not in content:
            raise RuntimeError('签到结果待确认，请检查当天日志，已阻止重复登录')
        return True

    def write(self, text):
        # Creating without a SHA fails if another run has already claimed this day.
        payload = {'message': self.path, 'branch': 'main',
                   'content': base64.b64encode(text.encode('utf-8')).decode('ascii')}
        if self.sha:
            payload['sha'] = self.sha
        response = requests.put(self.url, headers=self.headers, json=payload,
                                timeout=15, allow_redirects=False)
        if response.status_code not in (200, 201):
            raise RuntimeError(f'Daily log write failed (HTTP {response.status_code})')
        self.sha = response.json()['content']['sha']
