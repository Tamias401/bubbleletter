#!/bin/bash
# 启动前端HTTP服务器

echo "正在启动前端HTTP服务器..."
echo "前端将在 http://localhost:8000 启动"
echo "请在浏览器中访问: http://localhost:8000/index.html"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

cd "$(dirname "$0")/frontend"
python3 -m http.server 8000

