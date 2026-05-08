@echo off
rem =============================================================
rem  个人隐私合规检测工具 - 启动脚本
rem  双击即可启动，自动检测并重启服务器
rem =============================================================

set PYTHON_PATH=C:\Users\admin\AppData\Local\Programs\Python\Python37\python.exe
set SCRIPT_DIR=%~dp0
set SERVER_SCRIPT=%SCRIPT_DIR%server.py
set LOG_FILE=%SCRIPT_DIR%server.log

rem 检查文件是否存在
if not exist "%SERVER_SCRIPT%" (
    echo 错误: 找不到 server.py
    pause
    exit /b 1
)

rem 找到并杀死旧进程（占用8081端口的）
echo 正在停止旧进程...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8081 ^| findstr LISTENING') do (
    echo  杀死 PID %%%a
    taskkill //F //PID %%%a >nul 2>&1
)
timeout /t 2 >nul

rem 启动服务器（后台运行，输出到日志）
echo 正在启动服务器...
echo. > "%LOG_FILE%"

rem 用 start /min 最小化窗口运行
start "" /min "%PYTHON_PATH%" "%SERVER_SCRIPT%" > "%LOG_FILE%" 2>&1

rem 等待启动
echo 等待服务器启动...
timeout /t 3 >nul

rem 检测是否启动成功
curl -s http://localhost:8081/status >nul 2>&1
if %errorlevel% equ 0 (
    echo.
    echo ==================================================
    echo  服务器启动成功！
    echo.
    echo  本机访问地址：
    echo    http://127.0.0.1:8081
    echo.

    rem 获取本机 IP 并显示
    ipconfig | findstr "IPv4" > "%SCRIPT_DIR%_ip.tmp" 2>nul
    if exist "%SCRIPT_DIR%_ip.tmp" (
        for /f "tokens=2 delims=:" %%i in ("%SCRIPT_DIR%_ip.tmp") do (
            set "IP_LINE=%%i"
        )
        for /f "tokens=1" %%b in ("%IP_LINE%") do set "TRIMMED_IP=%%b"
        echo  局域网访问地址：
        echo    http://%TRIMMED_IP%:8081
        del "%SCRIPT_DIR%_ip.tmp" >nul 2>&1
    )
    echo.
    echo  也可以查看日志：
    echo   %LOG_FILE%
    echo ==================================================
    echo.
    echo  现在用浏览器打开上面的地址即可！
    echo  按任意键打开浏览器...
    pause >nul
    start http://127.0.0.1:8081
) else (
    echo.
    echo 错误: 服务器启动失败
    echo.
    echo  可能的原因：
    echo  1. 端口 8081 被其他程序占用
    echo  2. server.py 有语法错误
    echo  3. Python 路径不正确
    echo.
    echo  查看日志了解详情：
    echo   %LOG_FILE%
    echo.
    pause
)
