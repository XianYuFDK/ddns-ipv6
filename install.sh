#!/bin/bash
# IPv6 DDNS 安装脚本

echo "IPv6 DDNS 安装程序"
echo "=================="

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.6或更高版本"
    exit 1
fi

echo "Python版本信息:"
python3 --version

# 检查pip是否安装
if ! command -v pip3 &> /dev/null; then
    echo "错误: 未找到pip3，请先安装pip"
    exit 1
fi

# 安装依赖包
echo ""
echo "正在安装Python依赖包..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "错误: 依赖包安装失败"
    exit 1
fi

# 创建配置文件
if [ ! -f "config.ini" ]; then
    echo ""
    echo "正在创建配置文件..."
    cp config.ini.example config.ini
    echo "配置文件已创建: config.ini"
    echo "请编辑 config.ini 文件，填入您的腾讯云API密钥和域名信息"
else
    echo "配置文件已存在: config.ini"
fi

# 设置可执行权限
chmod +x ddns.py
chmod +x ddns_config.py

echo ""
echo "安装完成！"
echo ""
echo "下一步："
echo "1. 编辑 config.ini 文件，填入您的配置信息"
echo "2. 运行 python3 ddns_config.py 进行测试"
echo "3. 设置定时任务自动运行脚本"
echo ""
echo "更多详情请查看 README.md"