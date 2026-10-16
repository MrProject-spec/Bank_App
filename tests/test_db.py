import subprocess
import pytest
from unittest.mock import MagicMock
from lec_4_api.db import database


def test_db_create_table(monkeypatch):
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, 'run', fake_run)
    monkeypatch.setenv('DB_PASSWORD', 'adaggwfawd')

    database.db_create()
    fake_run.assert_called_once()
    command = fake_run.call_args.args[0]                    
    kwargs = fake_run.call_args.kwargs

    assert command[0] == 'psql'
    assert '-d' in command and 'bank_api' in command
    assert command[-1].endswith('schema.sql')                    # the file being run
    assert kwargs['check'] is True
    assert kwargs['env']['PGPASSWORD'] == 'adaggwfawd'  


def test_db_set_test(monkeypatch):
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, 'run', fake_run)
    monkeypatch.setenv('DB_PASSWORD', 'adaggwfawd')

    database.db_set_test()
    fake_run.assert_called_once()
    command = fake_run.call_args.args[0]                    
    kwargs = fake_run.call_args.kwargs

    assert command[0] == 'psql'
    assert '-d' in command and 'bank_api_test' in command
    assert command[-1].endswith('seed.sql')                 
    assert kwargs['check'] is True
    assert kwargs['env']['PGPASSWORD'] == 'adaggwfawd' 
    