#!/usr/bin/env python3
# 检查依赖包是否安装

import sys

def check_package(package_name):
    """检查包是否安装"""
    try:
        __import__(package_name)
        print(f"✅ {package_name} 已安装")
        return True
    except ImportError:
        print(f"❌ {package_name} 未安装")
        return False

print("🔍 检查依赖包...")

packages = ["torch", "sentence_transformers", "openai"]

all_installed = True
for pkg in packages:
    if not check_package(pkg):
        all_installed = False

if all_installed:
    print("\n🎉 所有依赖包已安装！")
else:
    print("\n⚠️ 部分依赖包缺失，需要安装:")
    print("pip install torch sentence-transformers openai")