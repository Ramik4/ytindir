"""
YTindir: Bilibili links with a language in them (bilibili.com/ru/video/BV…, /en/video/…), which the
site's own language switch and its share button give.

yt-dlp's Bilibili extractor only knows bilibili.com/video/<id>, so such a link fell to the generic
extractor, which found nothing but the page itself and stopped with "The extracted extension ('html')
is unusual". This extractor hands the same video, with its part number (?p=) and start time (?t=)
kept and the tracking parameters (spm_id_from, trackid…) left out, to yt-dlp's own extractor.
Plugin extractors are tried before yt-dlp's own.
"""

from yt_dlp.extractor.common import InfoExtractor
from yt_dlp.utils import parse_qs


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
