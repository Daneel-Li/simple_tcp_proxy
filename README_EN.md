# TCP Proxy Server

A simple TCP proxy server for transparent traffic forwarding and logging, designed to monitor communication between clients and servers.

**中文版**: [README.md](README.md)

## Features

- **Transparent Proxy**: Completely transparent to both client and server, no configuration changes required
- **Bidirectional Forwarding**: Supports both client-to-server and server-to-client data forwarding
- **Traffic Logging**: Detailed logging of all communication data, including hexadecimal format
- **Statistics**: Provides connection count, transmission byte count, and other statistics
- **Multi-threading**: Supports multiple concurrent connections


## Usage

### Basic Usage

```bash
python tcp_proxy.py <local_port> <remote_host> <remote_port> [--log-file log_filename]
```

### Parameters

- `local_port`: Port for the proxy server to listen on
- `remote_host`: IP address or domain name of the target server
- `remote_port`: Port of the target server
- `--log-file`: Log filename (optional, defaults to traffic.log)

### Usage Examples

Assuming your client originally connects to server A (example-server.com:8080), now you want to monitor through a proxy:

```bash
# Start proxy server, listening on local port 8080, forwarding to example-server.com:8080
python tcp_proxy.py 8080 example-server.com 8080

# Use custom log filename
python tcp_proxy.py 8080 example-server.com 8080 --log-file traffic.log
```

### Client Configuration

Change the client's server address from `example-server.com:8080` to `proxy_server_ip:8080`, so the client will connect to the proxy, and the proxy will transparently forward all traffic to the original server.

## Log Files

The proxy generates two formats of logs:

1. **Human-readable format** (`traffic.log`): Contains timestamps, connection information, and data summaries
2. **JSON format** (`traffic.log.json`): Contains complete structured data for programmatic analysis

### Log Examples

```
2024-01-15 10:30:15,123 - INFO - New connection: ('192.168.1.50', 54321)
2024-01-15 10:30:15,125 - INFO - Connected to remote server: example-server.com:8080
2024-01-15 10:30:15,200 - INFO - client->server ('192.168.1.50', 54321) -> example-server.com:8080: 32 bytes
2024-01-15 10:30:15,201 - INFO - Data: GET /api/status HTTP/1.1\r\nHost: example-server.com\r\n
```

## Docker Usage

### Quick Start

```bash
# Start the proxy
docker-compose up -d

# View logs
docker-compose logs -f tcp-proxy-demo

# Stop the proxy
docker-compose down
```

### Configuration

Edit `docker-compose.yml` to change the target server:

```yaml
command: ["python", "/app/tcp_proxy.py", "8888", "your-target-server.com", "8888", "--log-file", "/app/logs/proxy.log"]
```

## Troubleshooting

1. **Connection Failed**: Check firewall settings and port availability
2. **Data Loss**: Check network stability and proxy server performance
3. **Large Logs**: Regularly clean log files or use log rotation

## System Requirements

- Python 3.6+
- Supported OS: Windows, Linux, macOS
- Network permissions: Requires binding to specified ports

## License

This project is open source. Please refer to the license file for details.


