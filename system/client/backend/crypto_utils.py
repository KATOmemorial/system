import json
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

# 简单加密的密钥（实际应用中应该更安全地管理密钥）
ENCRYPTION_KEY = b'ThisIsASecretKey123'
IV = b'InitializationVe'

# 加密参数
def encrypt_parameters(params):
    # 将参数转换为JSON字符串
    params_json = json.dumps(params)

    # 加密
    cipher = AES.new(ENCRYPTION_KEY, AES.MODE_CBC, IV)
    encrypted_data = cipher.encrypt(pad(params_json.encode('utf-8'), AES.block_size))

    # 转换为base64字符串
    return base64.b64encode(encrypted_data).decode('utf-8')

# 解密参数
def decrypt_parameters(encrypted_params):
    # 解码base64字符串
    encrypted_data = base64.b64decode(encrypted_params)

    # 解密
    cipher = AES.new(ENCRYPTION_KEY, AES.MODE_CBC, IV)
    decrypted_data = unpad(cipher.decrypt(encrypted_data), AES.block_size)

    # 转换为参数对象
    return json.loads(decrypted_data.decode('utf-8'))