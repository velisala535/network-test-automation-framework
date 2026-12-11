"""Offline Cisco IOS-style OSPF/BGP change acceptance lab."""
import argparse
import html
import json
from ipaddress import IPv4Address
from pathlib import Path


def rows(raw, header):
    lines = raw.splitlines()
    for i, line in enumerate(lines):
        if line.split()[:len(header)] == header:
            return [line.split() for line in lines[i + 1:] if line.strip()]
    raise ValueError(f"Missing table header: {' '.join(header)}")


def parse_ospf(raw):
    peers = {}
    for fields in rows(raw, ['Neighbor', 'ID', 'Pri', 'State']):
        if len(fields) != 6:
            raise ValueError(f"Unsupported OSPF row: {fields}")
        peer = str(IPv4Address(fields[0]))
        state = fields[2].split('/')[0]
        if peer in peers or state not in {'DOWN', 'INIT', '2WAY', 'EXSTART', 'EXCHANGE', 'LOADING', 'FULL', 'ATTEMPT'}:
            raise ValueError(f"Duplicate peer or unknown OSPF state: {fields}")
        peers[peer] = state
    return peers


def parse_bgp(raw):
    peers = {}
    for fields in rows(raw, ['Neighbor', 'V', 'AS', 'MsgRcvd', 'MsgSent']):
        if len(fields) < 10:
            raise ValueError(f"Unsupported BGP row: {fields}")
        peer = str(IPv4Address(fields[0]))
        state = ' '.join(fields[9:])
        if peer in peers:
            raise ValueError(f"Duplicate BGP peer: {peer}")
        if state.isdecimal():
            peers[peer] = ('ESTABLISHED', int(state))
        elif state.split()[0] in {'Idle', 'Active', 'Connect', 'OpenSent', 'OpenConfirm', 'Closing'}:
            peers[peer] = (state, None)
        else:
            raise ValueError(f"Unsupported BGP state: {state}")
    return peers


def evaluate(intent, snapshot):
    if not isinstance(intent, dict) or not intent:
        raise ValueError('Intent must contain at least one device')
    result = {}
    for device, policy in intent.items():
        observed = snapshot.get(device)
        ospf = parse_ospf(observed['ospf']) if observed is not None else {}
        bgp = parse_bgp(observed['bgp']) if observed is not None else {}
        for peer in policy['ospf_full']:
            peer = str(IPv4Address(peer))
            state = ospf.get(peer, 'MISSING')
            result[(device, 'OSPF', peer)] = ('FULL', state, state == 'FULL')
        for peer, minimum in policy['bgp_min_prefixes'].items():
            peer = str(IPv4Address(peer))
            if type(minimum) is not int or minimum < 0:
                raise ValueError('BGP prefix minimum must be a nonnegative integer')
            state, count = bgp.get(peer, ('MISSING', None))
            actual = state if count is None else f'{state}, {count} prefixes'
            result[(device, 'BGP', peer)] = (f'ESTABLISHED, >= {minimum} prefixes', actual, count is not None and count >= minimum)
    if not result:
        raise ValueError('No checks defined')
    return result


def compare(intent, before, after):
    pre, post = evaluate(intent, before), evaluate(intent, after)
    return [{'device': key[0], 'protocol': key[1], 'peer': key[2],
             'expected': post[key][0], 'before': pre[key][1], 'after': post[key][1],
             'pre_pass': pre[key][2], 'post_pass': post[key][2],
             'change': ('REGRESSION' if pre[key][2] and not post[key][2] else
                        'RECOVERED' if not pre[key][2] and post[key][2] else
                        'UNCHANGED STATUS')}
            for key in pre]


def report_html(report):
    columns = ['device', 'protocol', 'peer', 'expected', 'before', 'after', 'pre_pass', 'post_pass', 'change']
    def cell(value):
        return html.escape(('PASS' if value else 'FAIL') if isinstance(value, bool) else str(value))
    passed = sum(row['post_pass'] for row in report)
    body = ''.join('<tr>' + ''.join(f'<td>{cell(row[c])}</td>' for c in columns) + '</tr>' for row in report)
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Routing change report</title>'
            '<style>body{font:16px system-ui;margin:2rem;color:#163047}table{border-collapse:collapse;width:100%}'
            'td,th{border:1px solid #cbd5e1;padding:10px;text-align:left}th{background:#e7eef5}</style>'
            '<h1>Routing change acceptance</h1><p>Source: supplied snapshots; provenance must be verified separately.</p>'
            f'<p>Post-change: {passed}/{len(report)} checks passed.</p><table><thead><tr>' +
            ''.join(f'<th>{cell(c.replace("_", " ").title())}</th>' for c in columns) +
            '</tr></thead><tbody>' + body + '</tbody></table></html>')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['intent', 'before', 'after', 'report']:
        parser.add_argument('--' + arg, required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        report = compare(*(json.loads(p.read_text(encoding='utf-8')) for p in [args.intent, args.before, args.after]))
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report_html(report), encoding='utf-8')
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        print(f'Input error: {exc}')
        return 2
    for row in report:
        print(f"{'PASS' if row['post_pass'] else 'FAIL'} | {row['device']} | {row['protocol']} | {row['peer']} | {row['change']}")
    passed = sum(row['post_pass'] for row in report)
    print(f'Summary | {passed} passed | {len(report)-passed} failed')
    return 0 if passed == len(report) else 1


if __name__ == '__main__':
    raise SystemExit(main())
