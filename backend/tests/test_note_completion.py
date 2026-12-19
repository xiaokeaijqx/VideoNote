import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.db import note_dao
from app.models.notes_model import AudioDownloadResult, NoteResult
from app.routers import note


@pytest.fixture
def run_task(monkeypatch):
    monkeypatch.setattr(note.task_serial_executor, 'run', lambda execute: execute())
    monkeypatch.setitem(sys.modules, 'app.services.vector_store', Mock())
    monkeypatch.setitem(sys.modules, 'app.routers.feishu', Mock())
    generator = note.NoteGenerator
    downloader = Mock()
    downloader.download_subtitles.return_value = None
    monkeypatch.setattr(generator, '_get_downloader', lambda *args: downloader)
    monkeypatch.setattr(generator, '_get_gpt', lambda *args: SimpleNamespace(total_tokens=1))
    audio = AudioDownloadResult('file', 'demo', 1, None, 'local', 'demo', {})
    monkeypatch.setattr(generator, '_download_media', lambda *args, **kw: audio)
    monkeypatch.setattr(generator, '_get_transcript', lambda *args, **kw: None)
    monkeypatch.setattr(generator, '_summarize_text', lambda *args, **kw: 'new content')
    monkeypatch.setattr(generator, '_save_metadata', lambda *args, **kw: None)

    def run(tid):
        note.run_note_task(tid, 'sample', 'local', 'fast', model_name='test', provider_id='test')

    return run


def test_retry_cannot_publish_old_content_as_new_result(run_task, monkeypatch):
    task = 'retry'
    note_dao.save_note(task, {'markdown': 'old content'})
    states = []
    save = note.save_note_to_file

    def observe(tid, result):
        states.append(note_dao.get_status(tid)['status'])
        save(tid, result)

    monkeypatch.setattr(note, 'save_note_to_file', observe)
    run_task(task)
    assert states == ['SAVING']
    assert note_dao.get_status(task)['status'] == 'SUCCESS'
    assert 'new content' in note_dao.load_note(task)['markdown']


def test_save_error_marks_task_failed(run_task, monkeypatch):
    monkeypatch.setattr(note, 'save_note_to_file', Mock(side_effect=OSError('write failed')))
    run_task('unwritable')
    assert note_dao.get_status('unwritable')['status'] == 'FAILED'
    assert note_dao.load_note('unwritable') is None


def test_empty_result_is_not_successful(run_task, monkeypatch):
    monkeypatch.setattr(note.NoteGenerator, 'generate', lambda *args, **kw: NoteResult('', None, None))
    run_task('empty')
    assert note_dao.get_status('empty')['status'] == 'FAILED'
    assert note_dao.load_note('empty') is None


def test_empty_summary_does_not_become_a_source_only_note(run_task, monkeypatch):
    monkeypatch.setattr(note.NoteGenerator, '_summarize_text', lambda *args, **kw: '  ')
    run_task('blank')
    assert note_dao.get_status('blank')['status'] == 'FAILED'
    assert note_dao.load_note('blank') is None
