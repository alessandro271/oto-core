"""Drive "delete" moves the file to Trash, it never deletes it permanently."""
from unittest.mock import MagicMock

import pytest


def _drive():
    from oto.tools.google.drive.lib.drive_client import DriveClient
    client = DriveClient.__new__(DriveClient)
    client.service = MagicMock()
    return client


def test_delete_file_moves_the_file_to_trash():
    client = _drive()
    out = client.delete_file("f1")
    update = client.service.files.return_value.update
    update.assert_called_once()
    assert update.call_args.kwargs["fileId"] == "f1"
    assert update.call_args.kwargs["body"] == {"trashed": True}
    assert update.call_args.kwargs["supportsAllDrives"] is True
    assert out == {"status": "success", "file_id": "f1", "trashed": True}


def test_delete_file_never_deletes_permanently():
    client = _drive()
    client.delete_file("f1")
    client.service.files.return_value.delete.assert_not_called()


def test_delete_file_reports_a_drive_error():
    from oto.tools.google.drive.lib.drive_client import DriveClientError
    client = _drive()
    client.service.files.return_value.update.return_value.execute.side_effect = RuntimeError("404")
    with pytest.raises(DriveClientError, match="Failed to delete file f1"):
        client.delete_file("f1")
