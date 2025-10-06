@echo off
chcp 65001
REM IPv6 DDNS 更新脚本启动器

echo 正在启动 IPv6 DDNS 更新脚本...

REM 检查配置文件是否存在
if not exist "config.ini" (
    echo 错误: 未找到配置文件 config.ini
    echo 请复制 config.ini.example 为 config.ini 并填入您的配置信息
    pause
    exit /b 1
)

REM 运行配置版本的脚本
python ddns_config.py

if %ERRORLEVEL% NEQ 0 (
    echo 脚本运行出错，错误代码: %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)

echo IPv6 DDNS 更新完成
pause