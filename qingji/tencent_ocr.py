"""
轻记 - 腾讯OCR服务模块
使用腾讯云OCR API进行图片文字识别
"""
import base64
import hashlib
import hmac
import time
import json
from datetime import datetime
from hashlib import sha256
from hmac import HMAC
import requests
import io
from PIL import Image, ImageEnhance, ImageFilter

from config import Config


def preprocess_image(image_data):
    """预处理图片以提高OCR识别准确率
    
    Args:
        image_data: 图片二进制数据
        
    Returns:
        bytes: 预处理后的图片二进制数据
    """
    try:
        # 打开图片
        img = Image.open(io.BytesIO(image_data))
        
        # 转换为RGB模式（如果是RGBA）
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # 提高对比度
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.5)
        
        # 提高锐度
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.3)
        
        # 轻微去噪
        img = img.filter(ImageFilter.MedianFilter(size=3))
        
        # 调整亮度
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.1)
        
        # 保存为JPEG格式
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=95)
        output.seek(0)
        
        return output.read()
    except Exception as e:
        print(f"图片预处理失败: {e}")
        return image_data


class TencentOCR:
    """腾讯云OCR服务类"""
    
    def __init__(self):
        """初始化OCR服务"""
        self.secret_id = Config.TENCENT_OCR_SECRET_ID
        self.secret_key = Config.TENCENT_OCR_SECRET_KEY
        self.enabled = Config.TENCENT_OCR_ENABLED
        
        # 腾讯云API配置
        self.endpoint = "ocr.tencentcloudapi.com"
        self.region = "ap-guangzhou"
        self.version = "2018-11-19"
        self.algorithm = "TC3-HMAC-SHA256"
    
    def _sign(self, secret_key, msg, algorithm=sha256):
        """生成HMAC签名"""
        # 处理bytes类型的secret_key
        if isinstance(secret_key, bytes):
            key_bytes = secret_key
        else:
            key_bytes = secret_key.encode('utf-8')
        
        # 处理bytes类型的msg
        if isinstance(msg, bytes):
            msg_bytes = msg
        else:
            msg_bytes = msg.encode('utf-8')
        
        return HMAC(key_bytes, msg_bytes, algorithm).digest()
    
    def _get_signature(self, payload, timestamp):
        """生成腾讯云API签名"""
        # 步骤1：拼接规范请求串
        http_request_method = "POST"
        canonical_uri = "/"
        canonical_querystring = ""
        ct = "application/json"
        canonical_headers = "content-type:%s\nhost:%s\n" % (ct, self.endpoint)
        signed_headers = "content-type;host"
        hashed_request_payload = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        canonical_request = (http_request_method + "\n" +
                            canonical_uri + "\n" +
                            canonical_querystring + "\n" +
                            canonical_headers + "\n" +
                            signed_headers + "\n" +
                            hashed_request_payload)
        
        # 步骤2：拼接待签名字符串
        date = datetime.utcfromtimestamp(timestamp).strftime("%Y-%m-%d")
        credential_scope = "%s/%s/tc3_request" % (date, self.endpoint.split('.')[0])
        hashed_canonical_request = hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()
        string_to_sign = (self.algorithm + "\n" +
                         str(timestamp) + "\n" +
                         credential_scope + "\n" +
                         hashed_canonical_request)
        
        # 步骤3：计算签名
        secret_date = self._sign(("TC3" + self.secret_key).encode("utf-8"), date)
        secret_service = self._sign(secret_date, self.endpoint.split('.')[0])
        secret_signing = self._sign(secret_service, "tc3_request")
        signature = self._sign(secret_signing, string_to_sign, sha256).hex()
        
        # 步骤4：拼接 Authorization
        authorization = (self.algorithm + " " +
                        "Credential=" + self.secret_id + "/" + credential_scope + ", " +
                        "SignedHeaders=" + signed_headers + ", " +
                        "Signature=" + signature)
        
        return authorization
    
    def _make_request(self, action, params):
        """发送腾讯云API请求"""
        print(f"_make_request: action={action}")
        
        if not self.enabled:
            print("OCR服务未启用")
            return None, "OCR服务未启用，请配置腾讯云API密钥"
        
        payload = json.dumps(params)
        timestamp = int(time.time())
        
        print(f"payload长度: {len(payload)}")
        print(f"timestamp: {timestamp}")
        
        # 生成签名
        authorization = self._get_signature(payload, timestamp)
        print(f"签名生成成功")
        
        # 构建请求头
        headers = {
            "Authorization": authorization,
            "Content-Type": "application/json",
            "Host": self.endpoint,
            "X-TC-Action": action,
            "X-TC-Timestamp": str(timestamp),
            "X-TC-Version": self.version,
            "X-TC-Region": self.region
        }
        
        # 发送请求
        url = "https://%s" % self.endpoint
        print(f"请求URL: {url}")
        
        try:
            print("开始发送请求...")
            response = requests.post(url, headers=headers, data=payload, timeout=30)
            print(f"响应状态码: {response.status_code}")
            
            result = response.json()
            print(f"响应内容: {result}")
            
            if response.status_code != 200:
                return None, f"API请求失败: {response.status_code}"
            
            if "Response" in result:
                if "Error" in result["Response"]:
                    error_msg = result["Response"]["Error"].get("Message", "未知错误")
                    print(f"API错误: {error_msg}")
                    return None, error_msg
                print("API调用成功")
                return result["Response"], None
            
            return None, "响应格式错误"
            
        except requests.exceptions.Timeout:
            print("请求超时")
            return None, "请求超时"
        except requests.exceptions.RequestException as e:
            print(f"网络请求错误: {str(e)}")
            return None, f"网络请求错误: {str(e)}"
        except json.JSONDecodeError:
            print("响应解析失败")
            return None, "响应解析失败"
    
    def recognize_general(self, image_data):
        """通用OCR识别
        
        Args:
            image_data: 图片二进制数据
            
        Returns:
            dict: 包含识别文本和置信度的结果
        """
        print("开始通用OCR识别...")
        
        # 预处理图片
        print("开始图片预处理...")
        processed_image = preprocess_image(image_data)
        print("图片预处理完成")
        
        # 将图片数据转为base64
        image_base64 = base64.b64encode(processed_image).decode('utf-8')
        print(f"图片base64编码长度: {len(image_base64)}")
        
        # 使用更精准的参数
        params = {
            "ImageBase64": image_base64,
            "IsWords": True  # 返回单字信息
        }
        
        print(f"调用腾讯OCR API: GeneralAccurateOCR")
        response, error = self._make_request("GeneralAccurateOCR", params)
        
        if error:
            print(f"腾讯OCR API调用失败: {error}")
            return None, error
        
        print(f"腾讯OCR API调用成功: {response}")
        
        # 解析识别结果
        text_items = response.get("TextDetections", [])
        print(f"识别到的文本项数: {len(text_items)}")
        
        # 提取所有文本
        all_text = []
        for item in text_items:
            text = item.get("DetectedText", "")
            confidence = item.get("Confidence", 0)
            print(f"文本: {text}, 置信度: {confidence}")
            all_text.append({
                "text": text,
                "confidence": confidence / 100  # 转换为0-1范围
            })
        
        # 合并文本
        full_text = " ".join([item["text"] for item in all_text])
        avg_confidence = sum([item["confidence"] for item in all_text]) / len(all_text) if all_text else 0
        
        print(f"合并后的文本: {full_text}")
        print(f"平均置信度: {avg_confidence}")
        
        return {
            "text": full_text,
            "confidence": avg_confidence,
            "details": all_text
        }, None
    
    def recognize_receipt(self, image_data):
        """票据OCR识别（适用于微信/支付宝截图）
        
        Args:
            image_data: 图片二进制数据
            
        Returns:
            dict: 包含识别文本和结构化信息的结果
        """
        # 将图片数据转为base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        params = {
            "ImageBase64": image_base64
        }
        
        response, error = self._make_request("VatInvoiceOCR", params)
        
        if error:
            # 如果票据识别失败，尝试使用通用OCR
            return self.recognize_general(image_data)
        
        # 解析票据识别结果
        items = response.get("VatInvoiceInfos", [])
        
        if not items:
            return self.recognize_general(image_data)
        
        # 提取关键信息
        result_text = []
        for item in items:
            # 提取金额相关信息
            if "TotalAmount" in item:
                result_text.append(f"金额: {item['TotalAmount']}")
            if "TotalTax" in item:
                result_text.append(f"税额: {item['TotalTax']}")
            if "AmountWithTax" in item:
                result_text.append(f"价税合计: {item['AmountWithTax']}")
            if "GoodsInfos" in item:
                for goods in item["GoodsInfos"]:
                    if "GoodsName" in goods:
                        result_text.append(f"商品: {goods['GoodsName']}")
                    if "TotalAmount" in goods:
                        result_text.append(f"金额: {goods['TotalAmount']}")
        
        full_text = " ".join(result_text)
        
        return {
            "text": full_text,
            "confidence": 0.95,
            "details": result_text
        }, None
    
    def recognize_image(self, image_data, use_receipt=False):
        """识别图片
        
        Args:
            image_data: 图片二进制数据
            use_receipt: 是否使用票据识别模式
            
        Returns:
            dict: OCR识别结果
        """
        if use_receipt:
            result, error = self.recognize_receipt(image_data)
        else:
            result, error = self.recognize_general(image_data)
        
        if error:
            return None, error
        
        return result, None


# 创建全局OCR实例
tencent_ocr = TencentOCR()


def call_tencent_ocr(image_data, use_receipt=False):
    """调用腾讯OCR识别图片
    
    Args:
        image_data: 图片二进制数据
        use_receipt: 是否使用票据识别模式
        
    Returns:
        dict: 包含text和confidence的OCR结果
    """
    result, error = tencent_ocr.recognize_image(image_data, use_receipt)
    
    if error:
        # 返回错误信息
        return {
            "text": "",
            "confidence": 0,
            "error": error
        }
    
    return result