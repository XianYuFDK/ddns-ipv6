# IPv6 DDNS 更新工具

这是一个基于Python的IPv6动态DNS更新工具，自动检测本地公网IPv6地址变化并更新腾讯云DNSPod的域名解析记录。

## 功能特点

- 🌐 **自动检测IPv6地址**：扫描本地网络接口，获取公网IPv6地址
- 🔄 **智能更新机制**：只在IP地址发生变化时才更新DNS记录
- 💾 **本地缓存**：记录上次IP地址，避免重复更新
- 🛡️ **安全验证**：只处理公网IPv6地址，忽略本地链路地址
- 📝 **详细日志**：提供清晰的运行状态和错误信息

## 系统要求

- Python 3.6+
- Windows/Linux/macOS
- 网络接口配置有公网IPv6地址
- 腾讯云账号及DNSPod权限

## 安装部署

### 1. 克隆或下载项目

```bash
git clone <repository-url>
cd ddns6
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

或手动安装所需包：

```bash
pip install tencentcloud-sdk-python psutil
```

### 3. 配置API密钥

编辑 `ddns.py` 文件，在配置区域填入您的信息：

```python
# 腾讯云 API 密钥 - 前往 https://console.cloud.tencent.com/cam/capi 获取
SECRET_ID = "您的SecretId"
SECRET_KEY = "您的SecretKey"

# 要操作的域名和子域名
DOMAIN = "example.com"     # 您的主域名
SUB_DOMAIN = "ipv6"        # 您要设置的子域名
```

### 4. 获取腾讯云API密钥

1. 登录 [腾讯云控制台](https://console.cloud.tencent.com/)
2. 访问 [API密钥管理](https://console.cloud.tencent.com/cam/capi)
3. 点击"新建密钥"生成 SecretId 和 SecretKey
4. 将生成的密钥配置到脚本中

### 5. 运行测试

```bash
# Linux/macOS
python ddns.py

# Windows
python ddns.py
# 或双击运行 run.bat
```

## 使用方法

### 手动运行

```bash
python ddns.py
```

### Windows批处理运行

双击 `run.bat` 文件，或在命令行中执行：

```cmd
run.bat
```

### 设置定时任务

#### Windows 任务计划程序

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器（建议每5-30分钟运行一次）
4. 操作选择"启动程序"，程序/脚本填入批处理文件路径

#### Linux Cron

编辑crontab：

```bash
crontab -e
```

添加定时任务（每10分钟检查一次）：

```cron
*/10 * * * * /usr/bin/python3 /path/to/ddns6/ddns.py
```

#### macOS Launchd

创建 `~/Library/LaunchAgents/com.user.ddns6.plist`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.user.ddns6</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/path/to/ddns6/ddns.py</string>
    </array>
    <key>StartInterval</key>
    <integer>600</integer>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
```

加载任务：

```bash
launchctl load ~/Library/LaunchAgents/com.user.ddns6.plist
```

## 配置说明

### 主要配置项

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `SECRET_ID` | 腾讯云API密钥ID | `AKIDxxxxxx` |
| `SECRET_KEY` | 腾讯云API密钥Key | `xxxxxxxx` |
| `DOMAIN` | 主域名 | `example.com` |
| `SUB_DOMAIN` | 子域名 | `ipv6`, `home`, `nas` |
| `CACHE_FILE` | IP缓存文件路径 | `last_ipv6.txt` |

### 日志输出示例

```
正在从本地网络接口扫描公网IPv6地址...
在接口 'eth0' 找到一个公网IPv6地址: 2001:db8:85a3::8a2e:370:7334
IP地址已变更: 旧IP=2001:db8:85a3::8a2e:370:7333, 新IP=2001:db8:85a3::8a2e:370:7334。准备更新DNS记录。
正在查询域名 'ipv6.example.com' 的解析记录...
找到现有解析记录: ID=123456, IP=2001:db8:85a3::8a2e:370:7333
IP地址不一致，准备将记录更新为: 2001:db8:85a3::8a2e:370:7334
成功: 域名解析记录已更新！
本地IP缓存已成功更新。
```

## 故障排除

### 常见问题

1. **未找到公网IPv6地址**
   - 确认网络接口已配置IPv6地址
   - 检查路由器IPv6设置
   - 确认ISP支持IPv6

2. **API调用失败**
   - 检查SecretId和SecretKey是否正确
   - 确认账号有DNSPod操作权限
   - 检查网络连接

3. **域名不存在**
   - 确认域名已在腾讯云DNSPod中添加
   - 检查域名拼写是否正确

### 调试模式

如需查看详细的调试信息，可以修改脚本添加更多日志输出。

## 安全注意事项

⚠️ **重要提醒**：
- 不要将包含真实API密钥的代码提交到公共代码仓库
- 建议使用环境变量或配置文件存储敏感信息
- 定期更新API密钥
- 限制API密钥权限范围

## 依赖包

- `tencentcloud-sdk-python`: 腾讯云SDK
- `psutil`: 系统和进程工具

## 许可证

本项目基于 MIT 许可证开源。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 更新日志

- v1.0.0: 初始版本，支持基本的IPv6 DDNS功能
- 自动检测本地公网IPv6地址
- 智能IP变更检测
- 支持腾讯云DNSPod API

---

如有问题或建议，请通过 Issues 与我们联系。