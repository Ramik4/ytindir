"""
YTindir: Instagram posts and reels that Instagram refuses to a logged-in account.

With an Instagram account in the cookies yt-dlp reads a post only from the website's media info API.
Instagram often answers it "HTTP Error 401: Unauthorized" while the account is still logged in
(too many requests, a check it wants done in the app...), and yt-dlp then stops, although the same
post opens for a logged-out visitor. Here such a post is read as a logged-out visitor (the
website's version, as yt-dlp does when the login is gone), and when that doesn't work either
(a private account's post) from the app's media info API with the account.
"""

from yt_dlp.extractor.instagram import InstagramIE, _id_to_pk
from yt_dlp.networking.exceptions import HTTPError
from yt_dlp.utils import ExtractorError, traverse_obj


class YTindirInstagramIE(InstagramIE, plugin_name='ytindir'):
    _APP_API = 'https://i.instagram.com/api/v1'
    _IOS_APP_ID = '124024574287414'
    _IOS_USER_AGENT = (
        'Instagram 361.0.0.35.82 (iPhone14,5; iOS 17_6; en_US; en; '
        'scale=3.00; 1170x2532; 674117118)')

    @staticmethod
    def _refused(e):
        return isinstance(e.cause, HTTPError) and e.cause.status in (401, 403)

    def _session_cookies(self):
        return [c for c in self.cookiejar
                if c.name == self._AUTH_COOKIE_NAME and 'instagram.com' in (c.domain or '')]

    def _set_logged_out(self, saved):
        for c in saved:
            try:
                self.cookiejar.clear(domain=c.domain, path=c.path, name=c.name)
            except KeyError:
                pass

    def _restore_login(self, saved):
        for c in saved:
            self.cookiejar.set_cookie(c)
        # cookies saved by a browser can belong to www.instagram.com only: the app API needs them too
        for name, morsel in self._get_cookies('https://www.instagram.com/').items():
            self._set_cookie('.instagram.com', name, morsel.value)

    def _app_media_info(self, video_id):
        return traverse_obj(self._download_json(
            f'{self._APP_API}/media/{_id_to_pk(video_id)}/info/', video_id,
            'Downloading video info (app)', headers={
                'User-Agent': self._IOS_USER_AGENT,
                'X-IG-App-ID': self._IOS_APP_ID,
                'Accept': '*/*',
            }), ('items', 0, {dict}))

    def _real_extract(self, url):
        if not self._is_logged_in:
            return super()._real_extract(url)
        try:
            return super()._real_extract(url)
        except ExtractorError as e:
            if not self._refused(e):
                raise
            refusal = e

        video_id = self._match_valid_url(url).group('id')
        self.report_warning(
            f'Instagram refused the post to the account in the cookies ({refusal.cause.status}), '
            'trying it as a logged-out visitor')
        saved = self._session_cookies()
        self._set_logged_out(saved)
        try:
            self._real_initialize()
            return super()._real_extract(url)
        except ExtractorError as e:
            visitor_error = e
        finally:
            self._restore_login(saved)

        # a private account's post: the app's API with the account
        if self._is_web_app:
            try:
                item = self._app_media_info(video_id)
                if item:
                    return self._extract_product(item)
            except ExtractorError as e:
                self.report_warning(f'The app\'s API failed too: {e.msg}')
        self.report_warning(f'Not as a logged-out visitor either: {visitor_error.msg}')
        raise refusal
