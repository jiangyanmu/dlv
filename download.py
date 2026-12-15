"""yt-dlp with three site fixes; the installed yt-dlp package is not modified.

- Bilibili: use backup URLs for the CDN affected by HTTP 567
  (https://github.com/yt-dlp/yt-dlp/issues/17847).
- Local DNS cannot resolve some hosts (e.g. www.xiaohongshu.com):
  fall back to Cloudflare DNS-over-HTTPS inside this process only.
- xhslink.com short links: read the first redirect ourselves, because following
  it all the way ends on a rednote.com login page.

Usage: python download.py [yt-dlp options] URL
"""
import json
import socket
import sys
import urllib.error
import urllib.request
from copy import deepcopy
from urllib.parse import urlsplit

import yt_dlp
from yt_dlp.extractor.bilibili import BilibiliBaseIE

BAD_BILI_CDN = 'upos-sz-mirrorcosov.bilivideo.com'


def prefer_backup_urls(value):
    if isinstance(value, list):
        for item in value:
            prefer_backup_urls(item)
    elif isinstance(value, dict):
        backups = value.get('backupUrl') or value.get('backup_url') or []
        if isinstance(backups, str):
            backups = [backups]
        backup = next((url for url in backups if isinstance(url, str)
                       and urlsplit(url).scheme in ('http', 'https')
                       and urlsplit(url).hostname
                       and urlsplit(url).hostname != BAD_BILI_CDN), None)
        for key in ('baseUrl', 'base_url', 'url'):
            url = value.get(key)
            if backup and isinstance(url, str) and urlsplit(url).hostname == BAD_BILI_CDN:
                value[key] = backup
        for item in value.values():
            if isinstance(item, (list, dict)):
                prefer_backup_urls(item)


_getaddrinfo = socket.getaddrinfo
_doh_cache = {}


def _doh(host):
    if host not in _doh_cache:
        req = urllib.request.Request(
            f'https://cloudflare-dns.com/dns-query?name={host}&type=A',
            headers={'accept': 'application/dns-json'})
        answers = json.load(urllib.request.urlopen(req, timeout=10)).get('Answer', [])
        _doh_cache[host] = [a['data'] for a in answers if a['type'] == 1]
    return _doh_cache[host]


def getaddrinfo(host, port, *args, **kwargs):
    try:
        return _getaddrinfo(host, port, *args, **kwargs)
    except socket.gaierror:
        ips = _doh(host) if isinstance(host, str) else []
        if not ips:
            raise
        return _getaddrinfo(ips[0], port, *args, **kwargs)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def expand_xhslink(url):
    """xhslink.com/... -> the www.xiaohongshu.com/discovery/item/... it redirects to."""
    if urlsplit(url).hostname != 'xhslink.com':
        return url
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        opener.open(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=10)
    except urllib.error.HTTPError as e:
        if e.headers.get('Location'):
            return e.headers['Location']
    return url


def main():
    socket.getaddrinfo = getaddrinfo

    original = BilibiliBaseIE.extract_formats

    def extract_formats(self, play_info):
        play_info = deepcopy(play_info)
        prefer_backup_urls(play_info)
        return original(self, play_info)

    BilibiliBaseIE.extract_formats = extract_formats

    args = [expand_xhslink(a) if a.startswith('http') else a for a in sys.argv[1:]]
    sys.exit(yt_dlp.main(args))


if __name__ == '__main__':
    main()
