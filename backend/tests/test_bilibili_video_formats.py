from unittest.mock import patch

import pytest
from yt_dlp import YoutubeDL

from app.downloaders.bilibili_downloader import BilibiliDownloader


VIDEO = {'url': 'https://example.org/media', 'format_id': 'v', 'ext': 'mp4', 'vcodec': 'avc1', 'acodec': 'none'}
AUDIO = {'url': 'https://example.org/media', 'format_id': 'a', 'ext': 'm4a', 'vcodec': 'none', 'acodec': 'mp4a'}
MUXED = {'url': 'https://example.org/media', 'format_id': 'av', 'ext': 'mp4', 'vcodec': 'avc1', 'acodec': 'mp4a'}


@pytest.mark.parametrize('formats', [[AUDIO, VIDEO], [MUXED, VIDEO], [MUXED]])
def test_video_download_selects_both_tracks(tmp_path, formats):
    # 只模拟网络和文件写入，使用 yt-dlp 自身的格式选择器。
    def extract(ydl, url, download):
        select = ydl.build_format_selector(ydl.params['format'])
        choice, = select({'formats': formats, 'incomplete_formats': False, 'has_merged_format': MUXED in formats})
        assert choice['vcodec'] != 'none'
        assert choice['acodec'] != 'none'
        (tmp_path / 'BV1example.mp4').touch()
        return {'id': 'BV1example'}

    with patch.object(YoutubeDL, 'extract_info', extract):
        BilibiliDownloader().download_video('https://www.bilibili.com/video/BV1example', str(tmp_path))
