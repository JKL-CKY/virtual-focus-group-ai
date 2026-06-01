#!/bin/bash
echo "========================================"
echo " 虚拟焦点小组系统 - 启动脚本"
echo "========================================"

echo ""
echo "[1/2] 正在启动后端服务..."
cd backend
pip install -r requirements.txt
python main.py &
BACKEND_PID=$!

echo ""
echo "[2/2] 正在启动前端服务..."
cd ../frontend
npm install
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo " 系统启动中，请等待..."
echo " 前端地址: http://localhost:3000"
echo " 后端API:  http://localhost:8000"
echo " API文档:  http://localhost:8000/docs"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
