import sys
import threading
from types import SimpleNamespace
from unittest.mock import Mock

from app.db.note_dao import load_note
from app.models.audio_model import AudioDownloadResult
from app.routers import note


def test_index_runs_once_with_saved_note(monkeypatch):
    # 同步执行后台任务，使保存前触发的索引也能被稳定观测到。
    monkeypatch.setattr(note.task_serial_executor, 'run', lambda execute: execute())
    monkeypatch.setattr(threading.Thread, 'start', lambda self: self.run())
    seen = []
    store = Mock()
    store.VectorStoreManager.return_value.index_task.side_effect = lambda tid: seen.append(load_note(tid))
    monkeypatch.setitem(sys.modules, 'app.services.vector_store', store)
    monkeypatch.setitem(sys.modules, 'app.routers.feishu', Mock())
    generator = note.NoteGenerator
    downloader = Mock()
    downloader.download_subtitles.return_value = None
    audio = AudioDownloadResult('file', 'demo', 1, None, 'local', 'demo', {})
    monkeypatch.setattr(generator, '_get_downloader', lambda *args: downloader)
    monkeypatch.setattr(generator, '_get_gpt', lambda *args: SimpleNamespace(total_tokens=1))
    monkeypatch.setattr(generator, '_download_media', lambda *args, **kw: audio)
    monkeypatch.setattr(generator, '_get_transcript', lambda *args, **kw: None)
    monkeypatch.setattr(generator, '_summarize_text', lambda *args, **kw: 'index me')
    monkeypatch.setattr(generator, '_save_metadata', lambda *args, **kw: None)

    note.run_note_task('indexing', 'sample', 'local', 'fast', model_name='test', provider_id='test')
    assert len(seen) == 1
    assert 'index me' in seen[0]['markdown']
