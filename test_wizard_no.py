import sys
from unittest.mock import patch
import nexus_prime.main as main

with patch('questionary.confirm') as mock_confirm:
    mock_confirm.return_value.ask.return_value = False
    try:
        main.first_run_wizard()
    except SystemExit as e:
        print(f"Exited with {e.code}")
