@echo off
echo ========================================
echo  虚拟焦点小组系统 - 启动脚本
echo ========================================

echo.
echo [1/2] 正在启动后端服务...
start "Backend" cmd /k "cd backend && pip install -r requirements.txt && python main.py"

echo.
echo [2/2] 正在启动前端服务...
start "Frontend" cmd /k "cd frontend && npm install && npm run dev"

echo.
echo ========================================
echo  系统启动中，请等待...
echo  前端地址: http://localhost:3000
echo  后端API:  http://localhost:8000
echo  API文档:  http://localhost:8000/docs
echo ========================================
echo.
pause
