import sys
from unittest.mock import patch
import nexus_prime.tui as tui

def test_wizard_no_run():
    with patch('questionary.select') as mock_select:
        mock_select.return_value.ask.return_value = False
        try:
            tui.run_tui_wizard()
        except SystemExit:
            pass
