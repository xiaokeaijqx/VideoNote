import json
from dataclasses import asdict
from unittest.mock import Mock, patch

import pytest

from app.enmus.task_status_enums import TaskStatus
from app.models.audio_model import AudioDownloadResult
from app.services.note import NoteGenerator


@pytest.mark.parametrize('cached', [False, True])
@pytest.mark.parametrize('understanding, grid', [(False, []), (False, [3, 3]), (True, [3, 3])])
def test_screenshot_only_needs_video_not_grids(tmp_path, cached, understanding, grid):
    generator = NoteGenerator()
    video = tmp_path / 'video.mp4'
    video.touch()
    audio = AudioDownloadResult('audio.mp3', 'demo', 30, None, 'local', 'demo', {}, str(video))
    cache = tmp_path / 'demo_audio.json'
    if cached:
        cache.write_text(json.dumps(asdict(audio)), encoding='utf-8')
    downloader = Mock()
    downloader.download_video.return_value = str(video)
    downloader.download.return_value = audio
    with patch('app.services.note.VideoReader') as reader:
        generator._download_media(
            downloader=downloader, video_url='demo', quality='fast', audio_cache_file=cache,
            status_phase=TaskStatus.DOWNLOADING, platform='local', output_path=str(tmp_path),
            screenshot=True, video_understanding=understanding, video_interval=6, grid_size=grid,
        )
    assert generator.video_path == video
    if understanding:
        reader.return_value.run.assert_called_once_with()
    else:
        reader.assert_not_called()
        assert generator.video_img_urls == []
