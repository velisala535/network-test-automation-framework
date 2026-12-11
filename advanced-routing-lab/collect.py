"""Read-only Netmiko collector for an authorized Cisco IOS lab device."""
import argparse
import getpass
import json
from pathlib import Path


def collect(connect, host, username, password, name):
    with connect(device_type='cisco_ios', host=host, username=username,
                 password=password, ssh_strict=True, system_host_keys=True) as session:
        return {name: {'ospf': session.send_command('show ip ospf neighbor'),
                       'bgp': session.send_command('show ip bgp summary')}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['host', 'username', 'name', 'output']:
        parser.add_argument('--' + key, required=True)
    args = parser.parse_args()
    from netmiko import ConnectHandler
    snapshot = collect(ConnectHandler, args.host, args.username, getpass.getpass('SSH password: '), args.name)
    Path(args.output).write_text(json.dumps(snapshot, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
