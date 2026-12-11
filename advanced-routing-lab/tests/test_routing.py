import json
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from routing import compare, parse_bgp, parse_ospf, report_html, main, evaluate
from collect import collect

F = Path(__file__).resolve().parents[1] / 'fixtures'
def load(name):
    return json.loads((F / (name + '.json')).read_text())


def test_healthy():
    report = compare(load('intent'), load('before'), load('after-pass'))
    assert len(report) == 4 and all(r['post_pass'] for r in report)
    assert report[2]['before'] != report[2]['after']


def test_regression():
    report = compare(load('intent'), load('before'), load('after-fail'))
    assert sum(r['post_pass'] for r in report) == 1
    assert sum(r['change'] == 'REGRESSION' for r in report) == 3


def test_recovered():
    assert sum(r['change'] == 'RECOVERED' for r in compare(load('intent'), load('after-fail'), load('after-pass'))) == 3


def test_missing_device():
    assert not any(r[2] for r in evaluate(load('intent'), {}).values())


@pytest.mark.parametrize('parser', [parse_ospf, parse_bgp])
def test_bad_header(parser):
    with pytest.raises(ValueError):
        parser('not a routing table')


def test_bad_row():
    with pytest.raises(ValueError):
        parse_bgp(load('before')['branch-a']['bgp'] + 'nonsense')


def test_invalid_policy():
    intent = load('intent')
    intent['branch-a']['bgp_min_prefixes']['192.0.2.1'] = -1
    with pytest.raises(ValueError):
        evaluate(intent, load('before'))


def test_html_escaping():
    report = compare(load('intent'), load('before'), load('after-pass'))
    report[0]['device'] = '<script>'
    page = report_html(report)
    assert '&lt;script&gt;' in page and '<script>' not in page and '4/4' in page


@pytest.mark.parametrize('after,code', [('after-pass',0), ('after-fail',1), ('missing',2)])
def test_cli(tmp_path, after, code):
    output = tmp_path / 'report.html'
    assert main(['--intent', str(F/'intent.json'), '--before', str(F/'before.json'), '--after', str(F/(after+'.json')), '--report', str(output)]) == code
    assert output.exists() == (code != 2)


def test_netmiko_mock():
    connect = MagicMock()
    session = connect.return_value.__enter__.return_value
    session.send_command.side_effect = ['ospf output', 'bgp output']
    assert collect(connect,'router.example','labuser','fake','branch-a') == {'branch-a': {'ospf':'ospf output','bgp':'bgp output'}}
    assert connect.call_args.kwargs['ssh_strict'] is True
    assert [c.args[0] for c in session.send_command.call_args_list] == ['show ip ospf neighbor','show ip bgp summary']
