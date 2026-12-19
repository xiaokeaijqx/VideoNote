from unittest.mock import Mock, patch

import pytest

from app.downloaders.bilibili_subtitle import BilibiliSubtitleFetcher
from app.utils.url_parser import extract_video_id


URL = 'https://www.bilibili.com/video/BV1abc1234'


@pytest.mark.parametrize('query, suffix', [
    ('', ''), ('?p=1', '_p1'), ('?t=90&p=02#top', '_p2'), ('?p=0', ''), ('?p=x', ''),
])
def test_cache_id(query, suffix):
    assert extract_video_id(URL + query, 'bilibili') == 'BV1abc1234' + suffix


def test_short_link_preserves_part():
    with patch('app.utils.url_parser.resolve_bilibili_short_url', return_value=URL + '?p=2'):
        assert extract_video_id('https://b23.tv/example', 'bilibili') == 'BV1abc1234_p2'


@pytest.mark.parametrize('query, expected', [('', 101), ('?p=1', 101), ('?p=2', 202), ('?p=3', None)])
def test_subtitle_request_uses_plain_bvid_and_selected_cid(query, expected):
    fetcher = BilibiliSubtitleFetcher()
    view = {'cid': 101, 'pages': [{'page': 1, 'cid': 101}, {'page': 2, 'cid': 202}]}
    response = Mock()
    response.json.return_value = {'code': 0, 'data': view}
    with patch('app.downloaders.bilibili_subtitle.requests.get', return_value=response) as get, \
            patch.object(fetcher, '_list_subtitles', return_value=[]) as tracks:
        fetcher.fetch_subtitles(URL + query)
    assert get.call_args.kwargs['params'] == {'bvid': 'BV1abc1234'}
    if expected is None:
        tracks.assert_not_called()
    else:
        tracks.assert_called_once_with('BV1abc1234', expected)
