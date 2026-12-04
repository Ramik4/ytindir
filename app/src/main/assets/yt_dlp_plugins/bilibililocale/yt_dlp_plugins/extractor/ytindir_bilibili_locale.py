"""
YTindir: Bilibili links with a language in them (bilibili.com/ru/video/BV…, /en/video/…), which the
site's own language switch and its share button give.

yt-dlp's Bilibili extractor only knows bilibili.com/video/<id>, so such a link fell to the generic
extractor, which found nothing but the page itself and stopped with "The extracted extension ('html')
is unusual". This extractor hands the same video, with its part number (?p=) and start time (?t=)
kept and the tracking parameters (spm_id_from, trackid…) left out, to yt-dlp's own extractor.
Plugin extractors are tried before yt-dlp's own.

Also: outside China Bilibili gives its streams on Akamai (upos-*-mirrorakam.akamaized.net), which
often answers 403 Forbidden to the download (yt-dlp issue #18141, no fix yet). Each stream comes
with backup links (backupUrl) on Bilibili's own servers (*.bilivideo.com / .cn), which yt-dlp
doesn't use: here a stream on Akamai takes its first backup link that isn't, when it has one.
"""

import urllib.parse

from yt_dlp.extractor import bilibili as _bilibili
from yt_dlp.extractor.common import InfoExtractor
from yt_dlp.utils import parse_qs, traverse_obj


def _is_akamai(url):
    host = urllib.parse.urlparse(url or '').hostname or ''
    return 'akamaized' in host or 'mirrorakam' in host


def _prefer_bilibili_cdn(play_info):
    streams = traverse_obj(play_info, ('dash', (('video', ...), ('audio', ...), ('dolby', 'audio', ...),
                                                ('flac', 'audio')), {dict}))
    for stream in streams:
        for key in ('baseUrl', 'base_url', 'url'):
            if stream.get(key):
                break
        else:
            continue
        if not _is_akamai(stream[key]):
            continue
        backups = traverse_obj(stream, (('backupUrl', 'backup_url'), ..., {str})) or []
        better = next((b for b in backups if b.startswith('http') and not _is_akamai(b)), None)
        if better:
            stream[key] = better
    return play_info


_original_extract_formats = getattr(_bilibili.BilibiliBaseIE, 'extract_formats', None)
if _original_extract_formats is not None and not getattr(_original_extract_formats, '_ytindir', False):
    def _extract_formats(self, play_info):
        try:
            _prefer_bilibili_cdn(play_info)
        except Exception:  # never break the extractor itself
            pass
        return _original_extract_formats(self, play_info)
    _extract_formats._ytindir = True
    _bilibili.BilibiliBaseIE.extract_formats = _extract_formats


class YTindirBiliBiliLocaleIE(InfoExtractor):
    IE_NAME = 'BiliBili:locale'
    IE_DESC = 'Bilibili links with a language in them'
    _VALID_URL = (r'https?://(?:(?:www|m)\.)?bilibili\.com/(?:[a-z]{2}(?:-[a-zA-Z]{2,4})?)/'
                  r'video/(?P<id>(?:[aAbB][vV])[^/?#&]+)')
    _TESTS = []

    def _real_extract(self, url):
        video_id = self._match_id(url)
        query = parse_qs(url)
        keep = '&'.join(f'{k}={query[k][0]}' for k in ('p', 't') if query.get(k))
        target = f'https://www.bilibili.com/video/{video_id}/' + (f'?{keep}' if keep else '')
        return self.url_result(target, 'BiliBili', video_id)
