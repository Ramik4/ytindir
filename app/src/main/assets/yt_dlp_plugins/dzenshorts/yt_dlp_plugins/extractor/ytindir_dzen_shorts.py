"""
YTindir: Dzen shorts (dzen.ru/shorts/<id>).

yt-dlp has no extractor for them: the link is taken for a channel named "shorts" and fails with
KeyError('feedData') or KeyError('exportResponse') (yt-dlp issue #13459). A short is a Dzen video
with the same kind of id, so this extractor reads it like one: the short's own page first and, when
that page has no video data, the same id's video page (dzen.ru/video/watch/<id>).
Plugin extractors are tried before yt-dlp's own, so the channel extractor no longer sees shorts links.
"""

from yt_dlp.extractor.yandexvideo import ZenYandexIE
from yt_dlp.utils import ExtractorError, traverse_obj


class YTindirDzenShortsIE(ZenYandexIE):
    IE_NAME = 'dzen.ru:shorts'
    IE_DESC = 'Дзен shorts'
    _VALID_URL = r'https?://(?:zen\.yandex|dzen)\.ru/shorts/(?P<id>[a-z0-9-]+)'
    _TESTS = []

    def _fetch_ssr_data(self, url, video_id):
        try:
            new_id, ssr_data = super()._fetch_ssr_data(url, video_id)
        except ExtractorError as e:
            self.report_warning(f'{video_id}: {e.orig_msg}')
            new_id, ssr_data = video_id, {}
        if 'videoMetaResponse' in ssr_data:
            return new_id, ssr_data
        # the short's page may keep the video data deeper down
        meta = traverse_obj(ssr_data, (..., 'videoMetaResponse', {dict}), get_all=False)
        if meta:
            return new_id, {**ssr_data, 'videoMetaResponse': meta}
        self.to_screen(f'{video_id}: Reading the short as a video')
        watch_url = f'https://dzen.ru/video/watch/{video_id}'
        # its redirect (Yandex's login page) leads back to the watch page, which the shorts link does not match
        _, ssr_data = ZenYandexIE._fetch_ssr_data(_WatchIE(self._downloader), watch_url, video_id)
        return video_id, ssr_data


class _WatchIE(ZenYandexIE):
    """yt-dlp's video extractor under another name, only to read a watch page (not registered)"""
    _ENABLED = False
