"""Additional negative-path and CLI tests for the offline routing lab."""
import json
import runpy
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

import pytest

from routing import evaluate, parse_bgp, parse_ospf

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'fixtures'


def load(name):
    return json.loads((FIXTURES / f'{name}.json').read_text(encoding='utf-8'))


def test_malformed_ospf_row():
    raw = load('before')['branch-a']['ospf']
    with pytest.raises(ValueError, match='Unsupported OSPF row'):
        parse_ospf(raw + 'invalid row\n')


@pytest.mark.parametrize('variation', ['duplicate', 'unknown-state'])
def test_invalid_ospf_neighbor(variation):
    raw = load('before')['branch-a']['ospf']
    if variation == 'duplicate':
        raw += raw.splitlines()[1] + '\n'
    else:
        raw = raw.replace('FULL/DR', 'INVALID/DR', 1)
    with pytest.raises(ValueError, match='Duplicate peer or unknown OSPF state'):
        parse_ospf(raw)


def test_duplicate_bgp_neighbor():
    raw = load('before')['branch-a']['bgp']
    with pytest.raises(ValueError, match='Duplicate BGP peer'):
        parse_bgp(raw + raw.splitlines()[-1] + '\n')


def test_unknown_bgp_state():
    raw = load('before')['branch-a']['bgp']
    raw = raw.replace('00:10:00 8', '00:10:00 UNKNOWN', 1)
    with pytest.raises(ValueError, match='Unsupported BGP state'):
        parse_bgp(raw)


@pytest.mark.parametrize('intent', [{}, None])
def test_empty_or_invalid_intent(intent):
    with pytest.raises(ValueError, match='Intent must contain at least one device'):
        evaluate(intent, {})


def test_intent_without_checks():
    intent = {'branch-a': {'ospf_full': [], 'bgp_min_prefixes': {}}}
    with pytest.raises(ValueError, match='No checks defined'):
        evaluate(intent, {})


def test_routing_script_entrypoint(monkeypatch, tmp_path):
    output = tmp_path / 'report.html'
    script = ROOT / 'routing.py'
    monkeypatch.setattr(sys, 'argv', [str(script), '--intent', str(FIXTURES / 'intent.json'),
                                     '--before', str(FIXTURES / 'before.json'),
                                     '--after', str(FIXTURES / 'after-pass.json'),
                                     '--report', str(output)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(script), run_name='__main__')
    assert exc.value.code == 0
    assert '4/4 checks passed' in output.read_text(encoding='utf-8')


@pytest.mark.parametrize('fail_connection', [False, True])
def test_collector_script_entrypoint(monkeypatch, tmp_path, fail_connection):
    output = tmp_path / 'snapshot.json'
    script = ROOT / 'collect.py'
    connect = MagicMock()
    session = connect.return_value.__enter__.return_value
    session.send_command.side_effect = ['ospf output', 'bgp output']
    if fail_connection:
        connect.side_effect = ConnectionError('Simulated SSH failure')
    fake_netmiko = ModuleType('netmiko')
    fake_netmiko.ConnectHandler = connect
    monkeypatch.setitem(sys.modules, 'netmiko', fake_netmiko)
    monkeypatch.setattr('getpass.getpass', lambda prompt: 'test-only-password')
    monkeypatch.setattr(sys, 'argv', [str(script), '--host', 'router.example',
                                     '--username', 'labuser', '--name', 'branch-a',
                                     '--output', str(output)])
    if fail_connection:
        with pytest.raises(ConnectionError, match='Simulated SSH failure'):
            runpy.run_path(str(script), run_name='__main__')
        assert not output.exists()
    else:
        runpy.run_path(str(script), run_name='__main__')
        assert json.loads(output.read_text(encoding='utf-8')) == {
            'branch-a': {'ospf': 'ospf output', 'bgp': 'bgp output'}}
        assert 'test-only-password' not in output.read_text(encoding='utf-8')
        connect.assert_called_once_with(device_type='cisco_ios', host='router.example',
                                        username='labuser', password='test-only-password',
                                        ssh_strict=True, system_host_keys=True)
        assert [c.args[0] for c in session.send_command.call_args_list] == [
            'show ip ospf neighbor', 'show ip bgp summary']
        session_context = connect.return_value
        session_context.__exit__.assert_called_once()
