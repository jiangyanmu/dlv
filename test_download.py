from download import BAD_BILI_CDN, expand_xhslink, prefer_backup_urls

info = {'dash': {'video': [{'baseUrl': f'https://{BAD_BILI_CDN}/a.m4s',
                            'backupUrl': [f'https://{BAD_BILI_CDN}/b.m4s', 'https://ok.example/c.m4s']}]}}
prefer_backup_urls(info)
assert info['dash']['video'][0]['baseUrl'] == 'https://ok.example/c.m4s'

url = 'https://www.youtube.com/watch?v=x'
assert expand_xhslink(url) == url

print('ok')
