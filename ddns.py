# -*- coding: utf-8 -*-
"""
动态DNS更新脚本 - 适用于IPv6地址
"""
import json
import sys
import socket
import psutil
import configparser
import os

from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.dnspod.v20210323 import dnspod_client, models

# 配置文件路径
CONFIG_FILE = "config.ini"

class DDNSConfig:
    """配置管理类"""
    
    def __init__(self, config_file=CONFIG_FILE):
        self.config = configparser.ConfigParser()
        self.config_file = config_file
        self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if not os.path.exists(self.config_file):
            print(f"错误: 配置文件 '{self.config_file}' 不存在。")
            print("请复制 'config.ini.example' 为 'config.ini' 并填入您的配置信息。")
            sys.exit(1)
        
        try:
            self.config.read(self.config_file, encoding='utf-8')
        except Exception as e:
            print(f"错误: 读取配置文件失败: {e}")
            sys.exit(1)
    
    def get_tencent_credentials(self):
        """获取腾讯云凭证"""
        try:
            secret_id = self.config.get('tencent_cloud', 'secret_id')
            secret_key = self.config.get('tencent_cloud', 'secret_key')
            
            if secret_id == "您的SecretId" or secret_key == "您的SecretKey":
                print("错误: 请在配置文件中设置正确的腾讯云 API 密钥。")
                return None, None
            
            return secret_id, secret_key
        except Exception as e:
            print(f"错误: 读取腾讯云凭证失败: {e}")
            return None, None
    
    def get_dns_config(self):
        """获取DNS配置"""
        try:
            domain = self.config.get('dns_config', 'domain')
            sub_domain = self.config.get('dns_config', 'sub_domain')
            return domain, sub_domain
        except Exception as e:
            print(f"错误: 读取DNS配置失败: {e}")
            return None, None
    
    def get_cache_file(self):
        """获取缓存文件路径"""
        try:
            return self.config.get('settings', 'cache_file', fallback='last_ipv6.txt')
        except Exception as e:
            print(f"警告: 读取缓存文件配置失败，使用默认值: {e}")
            return 'last_ipv6.txt'


def is_public_ipv6(ip_str):
    """判断一个IPv6地址是否是公网地址 (Global Unicast Address)"""
    if not ip_str or not isinstance(ip_str, str):
        return False
    try:
        addr = socket.inet_pton(socket.AF_INET6, ip_str)
        return not (addr.startswith(b'\xfe\x80') or addr == b'\x00'*15 + b'\x01' or 
                   addr.startswith(b'\xfc') or addr.startswith(b'\xfd'))
    except socket.error:
        return False


def get_local_public_ipv6():
    """从本机网络接口获取公网IPv6地址"""
    print("正在从本地网络接口扫描公网IPv6地址...")
    try:
        all_addrs = psutil.net_if_addrs()
        for interface_name, addrs in all_addrs.items():
            for addr in addrs:
                if addr.family == socket.AF_INET6:
                    ipv6_address = addr.address.split('%')[0]
                    if is_public_ipv6(ipv6_address):
                        print(f"在接口 '{interface_name}' 找到一个公网IPv6地址: {ipv6_address}")
                        return ipv6_address
        print("错误: 未能在任何网络接口上找到有效的公网IPv6地址。", file=sys.stderr)
        return None
    except Exception as e:
        print(f"错误: 扫描本地网络接口时发生异常: {e}", file=sys.stderr)
        return None


def main():
    """主函数"""
    # 加载配置
    config = DDNSConfig()
    
    # 获取配置信息
    secret_id, secret_key = config.get_tencent_credentials()
    if not secret_id or not secret_key:
        return
    
    domain, sub_domain = config.get_dns_config()
    if not domain or not sub_domain:
        return
    
    cache_file = config.get_cache_file()
    
    print(f"配置信息: 域名={sub_domain}.{domain}, 缓存文件={cache_file}")
    
    # 1. 从本地获取当前的公网IPv6地址
    current_ipv6 = get_local_public_ipv6()
    if not current_ipv6:
        return

    # 2. 从缓存文件读取上一次的IP地址
    last_ipv6 = None
    try:
        with open(cache_file, 'r') as f:
            last_ipv6 = f.read().strip()
    except FileNotFoundError:
        print("未找到IP缓存文件，将首次运行并创建。")
    except Exception as e:
        print(f"警告: 读取IP缓存文件时出错: {e}")

    if current_ipv6 == last_ipv6:
        print(f"本地IP地址 ({current_ipv6}) 未发生变化，无需更新。")
        return
    
    print(f"IP地址已变更: 旧IP={last_ipv6}, 新IP={current_ipv6}。准备更新DNS记录。")

    try:
        # 实例化客户端
        cred = credential.Credential(secret_id, secret_key)
        http_profile = HttpProfile(endpoint="dnspod.tencentcloudapi.com")
        client_profile = ClientProfile(httpProfile=http_profile)
        client = dnspod_client.DnspodClient(cred, "", client_profile)

        # 3. 查询解析记录列表
        print(f"正在查询域名 '{sub_domain}.{domain}' 的解析记录...")
        req_list = models.DescribeRecordListRequest()
        req_list.from_json_string(json.dumps({"Domain": domain, "Subdomain": sub_domain, "RecordType": "AAAA"}))
        resp_list = client.DescribeRecordList(req_list)
        records = resp_list.RecordList

        record_id = None
        dns_ip = None
        if records:
            record = records[0]
            record_id = record.RecordId
            dns_ip = record.Value
            print(f"找到现有解析记录: ID={record_id}, IP={dns_ip}")

        # 4. 检查云端IP与当前IP是否一致
        if dns_ip == current_ipv6:
            print("云端DNS记录已是最新IP，无需更新。正在更新本地缓存...")
            with open(cache_file, 'w') as f:
                f.write(current_ipv6)
            print("本地IP缓存已更新。")
            return

        # 5. 更新或创建记录
        if record_id:
            print(f"IP地址不一致，准备将记录更新为: {current_ipv6}")
            req_modify = models.ModifyRecordRequest()
            req_modify.from_json_string(json.dumps({
                "Domain": domain, "RecordId": record_id, "SubDomain": sub_domain,
                "RecordType": "AAAA", "RecordLine": "默认", "Value": current_ipv6
            }))
            client.ModifyRecord(req_modify)
            print("成功: 域名解析记录已更新！")
        else:
            print(f"未找到AAAA记录，准备创建新记录，IP地址为: {current_ipv6}")
            req_create = models.CreateRecordRequest()
            req_create.from_json_string(json.dumps({
                "Domain": domain, "SubDomain": sub_domain, "RecordType": "AAAA",
                "RecordLine": "默认", "Value": current_ipv6,
            }))
            client.CreateRecord(req_create)
            print("成功: 新的域名解析记录已创建！")

        # 6. 更新本地缓存
        with open(cache_file, 'w') as f:
            f.write(current_ipv6)
        print("本地IP缓存已成功更新。")

    except TencentCloudSDKException as err:
        print(f"腾讯云 API 操作失败: {err}", file=sys.stderr)


if __name__ == "__main__":
    main()