# TCP代理服务器

一个简单的TCP代理服务器，用于透明转发流量并记录通信内容，帮助分析客户端与服务器之间的通信模式。

**English Version**: [README_EN.md](README_EN.md)

## 功能特点

- **透明代理**: 对客户端和服务器完全透明，无需修改任何配置
- **双向转发**: 支持客户端到服务器和服务器到客户端的双向数据转发
- **流量记录**: 详细记录所有通信数据，包括十六进制和ASCII格式
- **统计信息**: 提供连接数、传输字节数等统计信息
- **多线程**: 支持多个并发连接

## 使用方法

### 基本用法

```bash
python tcp_proxy.py <本地端口> <远程服务器地址> <远程端口> [--log-file 日志文件名]
```

### 参数说明

- `本地端口`: 代理服务器监听的端口
- `远程服务器地址`: 目标服务器的IP地址或域名
- `远程端口`: 目标服务器的端口
- `--log-file`: 日志文件名（可选，默认为 traffic.log）

### 使用示例

假设您的客户端原本连接到服务器A（example-server.com:8080），现在要通过代理监控：

```bash
# 启动代理服务器，监听本地8080端口，转发到example-server.com:8080
python tcp_proxy.py 8080 example-server.com 8080

# 使用自定义日志文件名
python tcp_proxy.py 8080 example-server.com 8080 --log-file traffic.log
```

### 配置客户端

将客户端的服务器地址从 `example-server.com:8080` 改为 `代理服务器IP:8080`，这样客户端就会连接到代理，代理会透明地转发所有流量到原始服务器。

## 日志文件

代理会生成两种格式的日志：

1. **人类可读格式** (`traffic.log`): 包含时间戳、连接信息和数据摘要
2. **JSON格式** (`traffic.log.json`): 包含完整的结构化数据，便于程序分析

### 日志示例

```
2024-01-15 10:30:15,123 - INFO - 新连接: ('192.168.1.50', 54321)
2024-01-15 10:30:15,125 - INFO - 已连接到远程服务器: example-server.com:8080
2024-01-15 10:30:15,200 - INFO - client->server ('192.168.1.50', 54321) -> example-server.com:8080: 32 bytes
2024-01-15 10:30:15,201 - INFO - Data: GET /api/status HTTP/1.1\r\nHost: example-server.com\r\n
```

## Docker 使用

### 快速启动

```bash
# 启动代理
docker-compose up -d

# 查看日志
docker-compose logs -f tcp-proxy-demo

# 停止代理
docker-compose down
```

### 配置

编辑 `docker-compose.yml` 来更改目标服务器：

```yaml
command: ["python", "/app/tcp_proxy.py", "8888", "your-target-server.com", "8888", "--log-file", "/app/logs/proxy.log"]
```

## 注意事项

- 确保代理服务器有足够的网络带宽
- 监控磁盘空间，日志文件可能会很大
- 在生产环境中使用时，注意数据安全和隐私
- 建议在测试环境中先验证代理功能

## 故障排除

1. **连接失败**: 检查防火墙设置和端口占用
2. **数据丢失**: 检查网络稳定性和代理服务器性能
3. **日志过大**: 定期清理日志文件或使用日志轮转

## 系统要求

- Python 3.6+
- 支持的操作系统: Windows, Linux, macOS
- 网络权限: 需要绑定指定端口

## 许可证

本项目为开源项目，详情请参考许可证文件。

---

**English Version**: [README_EN.md](README_EN.md)
