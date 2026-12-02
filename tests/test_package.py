import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/install.py'


class PackageTests(unittest.TestCase):
    def test_agent_models_and_roles(self):
        expected = {'alw_planner': ('gpt-6.2-astra', 'xhigh'),
                    'alw_implementer': ('gpt-6-luna', 'xhigh'),
                    'alw_reviewer': ('gpt-6.2-astra', 'high')}
        skill = (ROOT / 'skills/astra-luna-workflow/SKILL.md').read_text()
        self.assertTrue(skill.startswith('---\nname: astra-luna-workflow\n'))
        self.assertIn('description:', skill)
        for name, model in expected.items():
            config = tomllib.loads((ROOT / 'agents' / (name + '.toml')).read_text())
            self.assertEqual(config['name'], name)
            self.assertEqual((config['model'], config['model_reasoning_effort']), model)
            self.assertTrue(config['developer_instructions'].strip())
            self.assertIn(name, skill)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.codex = self.home / 'custom-codex'
        self.codex.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CODEX_HOME=str(self.codex))
        self.config = self.codex / 'config.toml'
        self.config.write_text('model = "custom-model"\n')
        self.global_agents = self.codex / 'AGENTS.md'
        self.global_agents.write_bytes(b'# Existing instructions\n')
        self.agent = self.codex / 'agents/alw_planner.toml'
        self.skill = self.home / '.agents/skills/astra-luna-workflow/SKILL.md'

    def run_installer(self, *args, status=0):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def test_install_check_uninstall(self):
        self.run_installer('--check', status=1)
        self.run_installer()
        self.run_installer()
        self.run_installer('--check')
        self.assertTrue(self.skill.is_file())
        self.assertTrue(self.agent.is_file())
        self.assertEqual(self.config.read_text(), 'model = "custom-model"\n')
        self.assertEqual(self.global_agents.read_bytes(), b'# Existing instructions\n')
        self.run_installer('--uninstall')
        self.assertFalse(self.agent.exists())
        self.assertFalse(self.skill.exists())

    def test_auto_idempotent(self):
        self.run_installer('--auto')
        data = self.global_agents.read_bytes()
        self.assertTrue(data.startswith(b'# Existing instructions\n'))
        self.run_installer('--auto')
        self.assertEqual(data, self.global_agents.read_bytes())
        self.run_installer('--uninstall')
        self.assertEqual(self.global_agents.read_bytes(), b'# Existing instructions\n')

    def test_conflict_preflight(self):
        self.agent.parent.mkdir()
        self.agent.write_text('custom')
        self.run_installer(status=1)
        self.assertFalse(self.skill.exists())
        self.assertEqual(self.agent.read_text(), 'custom')

    def test_modified_files_preserved(self):
        self.run_installer('--auto')
        self.agent.write_text('custom')
        self.global_agents.write_bytes(self.global_agents.read_bytes().replace(b'For substantial', b'For modified'))
        self.run_installer('--check', status=1)
        self.run_installer('--uninstall')
        self.assertEqual(self.agent.read_text(), 'custom')
        self.assertIn(b'For modified', self.global_agents.read_bytes())

    def test_symlink_conflict(self):
        self.agent.parent.mkdir()
        try:
            self.agent.symlink_to(self.config)
        except OSError:
            self.skipTest('Symlinks not available')
        self.run_installer(status=1)
        self.assertFalse(self.skill.exists())
        self.assertEqual(self.config.read_text(), 'model = "custom-model"\n')


if __name__ == '__main__':
    unittest.main()
