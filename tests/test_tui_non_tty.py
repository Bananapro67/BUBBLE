import io
import sys

import pytest

import nexus_prime.tui as tui


def test_run_tui_wizard_non_tty_stdin_exits_cleanly(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))

    def fail_prompt(*args, **kwargs):
        raise AssertionError("Prompt should not be invoked without a TTY")

    if tui.questionary:
        monkeypatch.setattr(tui.questionary, "select", fail_prompt)

    with pytest.raises(SystemExit) as exc_info:
        tui.run_tui_wizard()

    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    assert "requires a TTY" in out
