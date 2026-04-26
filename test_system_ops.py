import sys
import os

# Add the parent directory to the sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from nexus_prime.tools.system_ops import FileWriteTool, BashExecuteTool
import unittest
from unittest.mock import patch

class TestSystemOps(unittest.TestCase):
    @patch('nexus_prime.core.security_filter.requires_explicit_consent')
    def test_file_write_sensitive_path_abort(self, mock_confirm):
        mock_confirm.return_value = False
        tool = FileWriteTool()
        result = tool.execute('/etc/somefile', 'test')
        self.assertEqual(result, "Execution aborted by user or security policy.")
        mock_confirm.assert_called_once()

    @patch('nexus_prime.core.security_filter.requires_explicit_consent')
    @patch('os.makedirs')
    @patch('builtins.open', new_callable=unittest.mock.mock_open)
    def test_file_write_sensitive_path_proceed(self, mock_open, mock_makedirs, mock_confirm):
        mock_confirm.return_value = True
        tool = FileWriteTool()
        result = tool.execute('/etc/somefile', 'test')
        self.assertEqual(result, "Successfully wrote to '/etc/somefile'.")
        mock_confirm.assert_called_once()

    @patch('nexus_prime.core.security_filter.requires_explicit_consent')
    def test_bash_execute_destructive_command_abort(self, mock_confirm):
        mock_confirm.return_value = False
        tool = BashExecuteTool()
        result = tool.execute('rm -rf /')
        self.assertEqual(result['stdout'], "Execution aborted by user or security policy.")
        self.assertEqual(result['returncode'], 1)
        mock_confirm.assert_called_once()

    @patch('nexus_prime.core.security_filter.requires_explicit_consent')
    @patch('subprocess.run')
    def test_bash_execute_destructive_command_proceed(self, mock_run, mock_confirm):
        mock_confirm.return_value = True
        mock_run.return_value.stdout = "done"
        mock_run.return_value.stderr = ""
        mock_run.return_value.returncode = 0
        tool = BashExecuteTool()
        result = tool.execute('rm -rf /tmp/foo')
        self.assertEqual(result['stdout'], "done")
        self.assertEqual(result['returncode'], 0)
        mock_confirm.assert_called_once()

if __name__ == '__main__':
    unittest.main()
