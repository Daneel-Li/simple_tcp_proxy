#!/usr/bin/env python3
"""
TCP代理服务器 - 透明转发并记录流量
用于监控设备与服务器之间的通信
"""

import socket
import threading
import time
import argparse
import logging
from datetime import datetime
import json
import os

class TCPProxy:
    def __init__(self, local_port, remote_host, remote_port, log_file="traffic.log"):
        self.local_port = local_port
        self.remote_host = remote_host
        self.remote_port = remote_port
        self.log_file = log_file
        self.running = False
        
        # 设置日志
        self.setup_logging()
        
        # 统计信息
        self.stats = {
            'connections': 0,
            'bytes_sent': 0,
            'bytes_received': 0,
            'start_time': None
        }
    
    def setup_logging(self):
        """设置日志记录"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def log_traffic(self, direction, data, client_addr, remote_addr):
        """记录流量数据"""
        timestamp = datetime.now().isoformat()
        log_entry = {
            'timestamp': timestamp,
            'direction': direction,  # 'client->server' or 'server->client'
            'client_addr': client_addr,
            'remote_addr': remote_addr,
            'data_length': len(data),
            'data_hex': data.hex(),
            'data_ascii': ''.join([chr(b) if 32 <= b <= 126 else '.' for b in data])
        }
        
        # 写入JSON格式的日志
        with open(f"{self.log_file}.json", "a", encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        
        # 写入人类可读的日志
        self.logger.info(f"{direction} {client_addr} -> {remote_addr}: {len(data)} bytes")
        if len(data) <= 200:  # 只记录小数据包的内容
            # 纯十六进制显示
            hex_data = data.hex().upper()
            self.logger.info(f"Hex: {hex_data}")
    
    def handle_client(self, client_socket, client_addr):
        """处理客户端连接"""
        self.stats['connections'] += 1
        self.logger.info(f"新连接: {client_addr}")
        
        remote_socket = None
        try:
            # 连接到远程服务器
            remote_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            remote_socket.connect((self.remote_host, self.remote_port))
            self.logger.info(f"已连接到远程服务器: {self.remote_host}:{self.remote_port}")
            
            # 创建两个线程来转发数据
            def forward_data(source, destination, direction, source_addr, dest_addr):
                try:
                    while self.running:
                        data = source.recv(4096)
                        if not data:
                            break
                        
                        destination.send(data)
                        
                        # 记录流量
                        self.log_traffic(direction, data, source_addr, dest_addr)
                        
                        # 更新统计
                        if direction == 'client->server':
                            self.stats['bytes_sent'] += len(data)
                        else:
                            self.stats['bytes_received'] += len(data)
                            
                except Exception as e:
                    self.logger.error(f"转发数据时出错: {e}")
                finally:
                    try:
                        source.close()
                        destination.close()
                    except:
                        pass
            
            # 启动转发线程
            client_to_server = threading.Thread(
                target=forward_data,
                args=(client_socket, remote_socket, 'client->server', client_addr, f"{self.remote_host}:{self.remote_port}")
            )
            server_to_client = threading.Thread(
                target=forward_data,
                args=(remote_socket, client_socket, 'server->client', f"{self.remote_host}:{self.remote_port}", client_addr)
            )
            
            client_to_server.daemon = True
            server_to_client.daemon = True
            
            client_to_server.start()
            server_to_client.start()
            
            # 等待线程结束
            client_to_server.join()
            server_to_client.join()
            
        except Exception as e:
            self.logger.error(f"处理客户端连接时出错: {e}")
        finally:
            try:
                client_socket.close()
                if remote_socket:
                    remote_socket.close()
            except:
                pass
            self.logger.info(f"连接已关闭: {client_addr}")
    
    def start(self):
        """启动代理服务器"""
        self.running = True
        self.stats['start_time'] = datetime.now()
        
        # 创建服务器socket
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            server_socket.bind(('0.0.0.0', self.local_port))
            server_socket.listen(5)
            
            self.logger.info(f"TCP代理服务器启动，监听端口: {self.local_port}")
            self.logger.info(f"转发到: {self.remote_host}:{self.remote_port}")
            self.logger.info(f"日志文件: {self.log_file}")
            self.logger.info("按 Ctrl+C 停止服务器")
            
            while self.running:
                try:
                    client_socket, client_addr = server_socket.accept()
                    # 为每个客户端创建新线程
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_addr)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except KeyboardInterrupt:
                    self.logger.info("收到停止信号")
                    break
                except Exception as e:
                    self.logger.error(f"接受连接时出错: {e}")
                    
        except Exception as e:
            self.logger.error(f"启动服务器时出错: {e}")
        finally:
            self.running = False
            server_socket.close()
            self.print_stats()
    
    def print_stats(self):
        """打印统计信息"""
        if self.stats['start_time']:
            duration = datetime.now() - self.stats['start_time']
            self.logger.info("=" * 50)
            self.logger.info("代理服务器统计信息:")
            self.logger.info(f"运行时间: {duration}")
            self.logger.info(f"总连接数: {self.stats['connections']}")
            self.logger.info(f"发送字节数: {self.stats['bytes_sent']}")
            self.logger.info(f"接收字节数: {self.stats['bytes_received']}")
            self.logger.info("=" * 50)

def main():
    parser = argparse.ArgumentParser(description='TCP代理服务器 - 透明转发并记录流量')
    parser.add_argument('local_port', type=int, help='本地监听端口')
    parser.add_argument('remote_host', help='远程服务器地址')
    parser.add_argument('remote_port', type=int, help='远程服务器端口')
    parser.add_argument('--log-file', default='traffic.log', help='日志文件名 (默认: traffic.log)')
    
    args = parser.parse_args()
    
    # 创建并启动代理
    proxy = TCPProxy(args.local_port, args.remote_host, args.remote_port, args.log_file)
    
    try:
        proxy.start()
    except KeyboardInterrupt:
        print("\n正在停止代理服务器...")
    except Exception as e:
        print(f"启动代理时出错: {e}")

if __name__ == "__main__":
    main()
