from unittest.mock import patch

import pytest

from app.downloaders.bilibili_downloader import BilibiliDownloader


@pytest.mark.parametrize('metadata_only', [True, False])
def test_download_mode(tmp_path, metadata_only):
    url = 'https://www.bilibili.com/video/BV1example?p=2'
    opts = {'skip_download': True} if metadata_only else {}
    with patch('app.downloaders.bilibili_downloader.yt_dlp.YoutubeDL') as factory:
        ydl = factory.return_value.__enter__.return_value
        ydl.extract_info.return_value = {'id': 'BV1example_p2', 'title': 'part 2', 'duration': 42}
        audio = BilibiliDownloader().download(url, output_dir=str(tmp_path), **opts)
    ydl.extract_info.assert_called_once_with(url, download=not metadata_only)
    assert (audio.video_id, audio.title, audio.duration) == ('BV1example_p2', 'part 2', 42)
    params = factory.call_args.args[0]
    if metadata_only:
        assert not params.get('postprocessors')
        assert not audio.file_path
    else:
        assert params['postprocessors'][0]['key'] == 'FFmpegExtractAudio'
        assert audio.file_path == str(tmp_path / 'BV1example_p2.mp3')


def test_metadata_only_does_not_cache_a_missing_audio_file(tmp_path):
    from app.enmus.task_status_enums import TaskStatus
    from app.services.note import NoteGenerator

    cache = tmp_path / 'demo_audio.json'
    with patch('app.downloaders.bilibili_downloader.yt_dlp.YoutubeDL') as factory:
        ydl = factory.return_value.__enter__.return_value
        ydl.extract_info.return_value = {'id': 'BV1example', 'title': 'demo'}
        NoteGenerator()._download_media(
            downloader=BilibiliDownloader(), video_url='https://www.bilibili.com/video/BV1example',
            quality='fast', audio_cache_file=cache, status_phase=TaskStatus.DOWNLOADING,
            platform='bilibili', output_path=str(tmp_path), screenshot=False,
            video_understanding=False, video_interval=0, grid_size=[], skip_download=True,
        )
    assert not cache.exists()
    assert ydl.extract_info.call_count == 1
    assert ydl.extract_info.call_args.kwargs['download'] is False
