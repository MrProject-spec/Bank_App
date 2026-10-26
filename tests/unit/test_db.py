import subprocess
import pytest
from unittest.mock import MagicMock
from bank_api.db import database
import os

#OLD TESTS for db creation
''' 
def test_db_create_table(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "adaggwfawd")
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, "run", fake_run)
    
    database.db_create()
    fake_run.assert_called_once()
    command = fake_run.call_args.args[0]                    
    kwargs = fake_run.call_args.kwargs

    assert command[0] == "psql"
    assert "-d" in command and "bank_api" in command
    assert command[-1].endswith("schema.sql")                    # the file being run
    assert kwargs["check"] is True
    assert kwargs["env"]["PGPASSWORD"] == "adaggwfawd"  

def test_db_create_table_test(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "adaggwfawd")
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, "run", fake_run)


    database.db_create_test()
    fake_run.assert_called_once()
    command = fake_run.call_args.args[0]                    
    kwargs = fake_run.call_args.kwargs

    assert command[0] == "psql"
    assert "-d" in command and "bank_api_test" in command
    assert command[-1].endswith("schema.sql")                    # the file being run
    assert kwargs["check"] is True
    assert kwargs["env"]["PGPASSWORD"] == "adaggwfawd"  

def test_db_set_test(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "adaggwfawd")
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, "run", fake_run)
    

    database.db_set_test()
    fake_run.assert_called_once()
    command = fake_run.call_args.args[0]                    
    kwargs = fake_run.call_args.kwargs

    assert command[0] == "psql"
    assert "-d" in command and "bank_api_test" in command
    assert command[-1].endswith("seed.sql")                 
    assert kwargs["check"] is True
    assert kwargs["env"]["PGPASSWORD"] == "adaggwfawd" 

def test_run_sql_runtime_error(monkeypatch):
    monkeypatch.setenv("DB_PASSWORD", "")
    fake_run = MagicMock()
    monkeypatch.setattr(database.subprocess, "run", fake_run)
    with pytest.raises(RuntimeError,match="DB_PASSWORD is not set."):
            database._run_sql_file("bank_api_test", "schema.sql")

'''