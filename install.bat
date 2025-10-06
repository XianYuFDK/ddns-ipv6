@echo off
chcp 65001
REM IPv6 DDNS Windows 安装脚本

echo IPv6 DDNS 安装程序
echo ==================

REM 检查Python是否安装
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 错误: 未找到Python，请先安装Python 3.6或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python版本信息:
python --version

REM 检查pip是否可用
pip --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 错误: 未找到pip，请确保Python安装时包含了pip
    pause
    exit /b 1
)

REM 安装依赖包
echo.
echo 正在安装Python依赖包...
pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo 错误: 依赖包安装失败
    pause
    exit /b 1
)

REM 创建配置文件
if not exist "config.ini" (
    echo.
    echo 正在创建配置文件...
    copy config.ini.example config.ini
    echo 配置文件已创建: config.ini
    echo 请编辑 config.ini 文件，填入您的腾讯云API密钥和域名信息
) else (
    echo 配置文件已存在: config.ini
)

echo.
echo 安装完成！
echo.
echo 下一步：
echo 1. 编辑 config.ini 文件，填入您的配置信息
echo 2. 运行 run_config.bat 进行测试
echo 3. 设置Windows任务计划程序自动运行脚本
echo.
echo 更多详情请查看 README.md

pause