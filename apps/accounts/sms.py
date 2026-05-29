import random
import json
import os
from django.core.cache import cache

CODE_TTL = 300  # 验证码有效期（秒）
CODE_CACHE_PREFIX = "sms_code_"


def generate_code():
    return str(random.randint(100000, 999999))


def send_sms_code(phone):
    """发送验证码到手机，返回 (ok: bool, msg: str)"""
    code = generate_code()
    try:
        from alibabacloud_dysmsapi20170525.client import Client
        from alibabacloud_tea_openapi.models import Config
        from alibabacloud_dysmsapi20170525 import models as sms_models

        config = Config(
            access_key_id=os.getenv("ALIYUN_SMS_ACCESS_KEY"),
            access_key_secret=os.getenv("ALIYUN_SMS_SECRET"),
            endpoint="dysmsapi.aliyuncs.com",
        )
        client = Client(config)
        request = sms_models.SendSmsRequest(
            phone_numbers=phone,
            sign_name=os.getenv("ALIYUN_SMS_SIGN"),
            template_code=os.getenv("ALIYUN_SMS_TEMPLATE"),
            template_param=json.dumps({"code": code}),
        )
        resp = client.send_sms(request)
        if resp.body.code != "OK":
            return False, resp.body.message
    except ImportError:
        # SDK 未安装时降级为控制台打印（开发环境）
        print(f"[SMS] {phone} 验证码: {code}")

    cache.set(f"{CODE_CACHE_PREFIX}{phone}", code, CODE_TTL)
    return True, "发送成功"


def verify_sms_code(phone, code):
    cached = cache.get(f"{CODE_CACHE_PREFIX}{phone}")
    if cached and cached == code:
        cache.delete(f"{CODE_CACHE_PREFIX}{phone}")
        return True
    return False
