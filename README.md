# TERA TextAdmin

A standalone TERA ArbiterServer TextAdmin client and web dashboard.

## Requirements

- Python 3.8+
- No third-party dependencies (stdlib only)

## Running

All files must be in the same directory:

```
config.py
client.py
dashboard.py
server.py
cli.py
textadmin.py
```

### Send a single QA command

```bash
python textadmin.py send "connection"
python textadmin.py send "turn_netm on"
```

Exits with code `0` on success (`true` from server) or `1` on failure.

### Start the web dashboard

```bash
python textadmin.py serve
```

Opens the dashboard at <http://127.0.0.1:8083/>.

### Custom host / port

```bash
# Point at a remote ArbiterServer
python textadmin.py --arbiter-host 192.168.1.10 --arbiter-port 8082 send "connection"

# Bind the dashboard to all interfaces on a different port
python textadmin.py serve --host 0.0.0.0 --port 9090
```

## Prerequisites on the server side

In `ServerConfig.xml`, set `botIpMask` to include the machine running this
client (default is `127.0.0.1/32` for local use):

```xml
<botIpMask value="127.0.0.1/32"/>
```

## Command reference

See [textadmin_commands.txt](textadmin_commands.txt) for the full list of
available QA commands, protocol details, and known limitations.
