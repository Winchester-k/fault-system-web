#!/usr/bin/env python3
"""
故障原因查询系统前端服务器
使用Python内置的HTTP服务器提供静态文件
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import sys
import os

PORT = 3002
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), 'public')

class CORSRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)
    
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def start_server():
    """启动HTTP服务器"""
    os.chdir(FRONTEND_DIR)
    
    with socketserver.TCPServer(("", PORT), CORSRequestHandler) as httpd:
        print(f"前端服务器运行在 http://localhost:{PORT}")
        print(f"静态文件目录: {FRONTEND_DIR}")
        print("按 Ctrl+C 停止服务器")
        
        # 在浏览器中打开
        try:
            webbrowser.open(f'http://localhost:{PORT}')
        except:
            print("无法自动打开浏览器，请手动访问以上URL")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务器已停止")

if __name__ == "__main__":
    print("=" * 50)
    print("故障原因查询系统前端服务器")
    print("=" * 50)
    
    # 检查后端是否运行
    print("提示: 请确保后端FastAPI服务器正在运行 (http://localhost:8001)")
    print("如果后端未运行，请先启动后端:")
    print("cd ../backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001")
    print("=" * 50)
    
    start_server()