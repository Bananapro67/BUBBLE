import sys
from unittest.mock import patch, MagicMock
import nexus_prime.tui as tui

def test_wizard_run():
    with patch('questionary.select') as mock_select, \
         patch('questionary.text') as mock_text, \
         patch('questionary.checkbox') as mock_checkbox, \
         patch('questionary.password') as mock_password, \
         patch('questionary.confirm') as mock_confirm:
         
        # mock_select side_effect to return different values
        mock_select.return_value.ask.side_effect = [
            True, # phase_2_security (Continue?)
            "quickstart", # phase_3 config mode
            "Cloud", # phase_3 provider category
            "Skip for now", # phase_4 channel
            True, # phase_6 proactive mode
            "abort" # phase_7 hatch choice
        ]
        
        mock_text.return_value.ask.return_value = "mocked"
        mock_checkbox.return_value.ask.return_value = ["Skip for now"]
        mock_password.return_value.ask.return_value = "mock_pass"
        mock_confirm.return_value.ask.return_value = True
        
        try:
            tui.run_tui_wizard()
        except SystemExit:
            pass
