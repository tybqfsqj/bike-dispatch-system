import random
import json
import os
import logging
from pathlib import Path
from django.core.cache import cache

logger = logging.getLogger(__name__)

CODE_TTL = 300  # 验证码有效期（秒）
CODE_CACHE_PREFIX = "sms_code_"

# 开发模式日志文件路径（项目根目录）
_DEV_LOG = Path(__file__).resolve().parent.parent.parent / "sms_dev.log"


def generate_code():
    return str(random.randint(100000, 999999))


def _is_dev_mode():
    key = os.getenv("ALIYUN_SMS_ACCESS_KEY", "").strip()
    return not key or key == "your_access_key_here"


def _log_code(phone, code):
    msg = f"[SMS DEV] {phone} 验证码: {code}"
    print(msg, flush=True)
    logger.warning(msg)
    try:
        with open(_DEV_LOG, "a", encoding="utf-8") as f:
            from datetime import datetime
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")
    except Exception:
        pass


def send_sms_code(phone):
    """发送验证码，返回 (ok: bool, msg: str, dev_code: str|None)"""
    code = generate_code()
    aliyun_key = os.getenv("ALIYUN_SMS_ACCESS_KEY", "").strip()
    if _is_dev_mode():
        # 未配置阿里云，降级为开发模式
        _log_code(phone, code)
        cache.set(f"{CODE_CACHE_PREFIX}{phone}", code, CODE_TTL)
        return True, "发送成功", code
    else:
        try:
            from alibabacloud_dysmsapi20170525.client import Client
            from alibabacloud_tea_openapi.models import Config
            from alibabacloud_dysmsapi20170525 import models as sms_models

            config = Config(
                access_key_id=aliyun_key,
                access_key_secret=os.getenv("ALIYUN_SMS_SECRET"),
                endpoint="dysmsapi.aliyuncs.com",
            )
            client = Client(config)
            sms_request = sms_models.SendSmsRequest(
                phone_numbers=phone,
                sign_name=os.getenv("ALIYUN_SMS_SIGN"),
                template_code=os.getenv("ALIYUN_SMS_TEMPLATE"),
                template_param=json.dumps({"code": code}),
            )
            resp = client.send_sms(sms_request)
            if resp.body.code != "OK":
                return False, resp.body.message, None
        except ImportError:
            _log_code(phone, code)
            cache.set(f"{CODE_CACHE_PREFIX}{phone}", code, CODE_TTL)
            return True, "发送成功", code
        except Exception as e:
            logger.error(f"[SMS] 发送失败: {e}")
            return False, "短信发送失败，请稍后重试", None

    cache.set(f"{CODE_CACHE_PREFIX}{phone}", code, CODE_TTL)
    return True, "发送成功", None


def verify_sms_code(phone, code):
    cached = cache.get(f"{CODE_CACHE_PREFIX}{phone}")
    if cached and cached == code:
        cache.delete(f"{CODE_CACHE_PREFIX}{phone}")
        return True
    return False
