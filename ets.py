import requests
import time
import base64
import hashlib
import json
import winreg
import uuid
import os

ETSheaders={
    "Host": "api.ets100.com",
    "User-Agent": "libcurl-agent/1.0",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "*/*",
}

def read_registry(hkey_str, sub_key, value_name):
    # 将字符串映射到 winreg 的常量
    hkeys = {
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
        "HKCU": winreg.HKEY_CURRENT_USER
    }
    hkey = hkeys.get(hkey_str, winreg.HKEY_LOCAL_MACHINE)
    
    try:
        with winreg.OpenKey(hkey, sub_key) as key:
            value, _ = winreg.QueryValueEx(key, value_name)
            return str(value)  # 确保返回字符串
    except FileNotFoundError:
        return ""  # 找不到时返回空字符串

def gen_Mcode():
    data = ""
    data += read_registry("HKLM", r"SOFTWARE\Microsoft\Windows NT\CurrentVersion", "ProductId")
    data += read_registry("HKLM", r"SOFTWARE\Microsoft\Cryptography", "MachineGuid")
    data += read_registry("HKLM", r"SOFTWARE\ETSKey", "InstallDate")

    data_md5 = hashlib.md5(data.encode("utf-8")).hexdigest().upper()[8:24]
    mac_md5 = hashlib.md5(str(uuid.getnode()).encode("utf-8")).hexdigest().upper()[8:24]
    return f"{data_md5}|{mac_md5}"

def reqETS(url:str,Dbody:str)->dict:
    timestamp=int(time.time())
    Dbody_json=json.dumps(Dbody, ensure_ascii=False, separators=(",", ":"))
    Dbody_base64=base64.b64encode(Dbody_json.encode("utf-8")).decode("ascii")
    sign=hashlib.md5(("grlx" + str(timestamp) + Dbody_base64 + "555ffbe95ccf4e9535a110170b445ab8").encode("utf-8")).hexdigest()
    req={
        "body": Dbody_base64,
        "head": {
            "version": "1.0",
            "sign": sign,
            "pid": "grlx",
            "time": timestamp
        }
    }
    return requests.post(url=url,json=req,headers=ETSheaders).json()

class User:
    hwlDict:dict={}
    def __init__(self,username,password)->str:
        self.username=str(username)
        self.password=str(password)
        try:
            self.device_code=open("./device_code").read()
        except:
            self.device_code=gen_Mcode()
            dcf=open("./device_code","w")
            dcf.write(self.device_code)
            dcf.close()
        Dbody=[{
        "r": "user/login",
        "params": {
            "sn": "test",
            "phone": self.username,
            "password": self.password,
            "device_code": self.device_code,
            "device_name": "DESKTOPS",
            "version": "3",
            "local_ip": "127.0.0.1",
            "system": "4",
            "global_client_version": "5.4.5",
            "sign_response": 1
        }
    }]
        login_data=reqETS('https://api.ets100.com/user/login',Dbody)
        if login_data[0]["code"]==30014:
            print("pass rebind login")
            Dbody[0]['r']="user/rebind-code"
            Dbody[0]["params"]['version']="2"
            Dbody[0]["params"]['code']="0"
            Dbody[0]["params"]['email']=""
            login_data=reqETS('https://api.ets100.com/user/rebind-code',Dbody)
        self.token=login_data[0]['body']['token']
        Dbody=[{
            "r": "m/ecard/list",
            "params":{
            "sn": "test",
            "token":self.token,
            "version": "3",
            "local_ip": "127.0.0.1",
            "global_client_version": "5.4.5",
            "sign_response": 1
        }
        }]
        ecard_data=reqETS("https://api.ets100.com/m/ecard/list",Dbody)
        self.pid=ecard_data[0]['body']['0']['parent_id']
    def get_homeWorkList(self):
        Dbody=[{
                "r": "g/homework/list",
                "params": {
                    "sn": "test",
                    "token":self.token,
                    "parent_account_id":self.pid,
                    "limit":"0",
                    "status":"1",
                    "offset":"0",
                    "max_end_time":"",
                    "max_homework_id":"",
                    "min_end_time":"",
                    "min_homework_id":"",
                    "get_to_do_count":1,
                    "show_old_homework":1,
                    "parent_homework_id":"",
                    "get_all_count":1,
                    "check_pass":1,
                    "get_to_overtime_count":1,
                    "version": "3",
                    "system": "4",
                    "global_client_version": "5.4.5",
                    "sign_response": 1
                }
            }]
        hwl=reqETS("https://api.ets100.com/g/homework/list",Dbody)
        print(hwl)
        hwlDict={}
        for _ in hwl[0]['body']['data']:
            w=[]
            for k in _["struct"]['contents']:
                w.append({
                    'code_id':k['code_id'],
                    'group_name':k['group_name'],
                    'url':k['url'],
                })
            hwlDict[_['set_id']]={"name":_["name"],"contents":w}
        self.hwlDict=hwlDict
        return hwlDict
    def save_homeWork(self,hwid:str):
            cdnHeaders={
                "Host": "cdn.subject.ets100.com",
                "User-Agent": "libcurl-agent/1.0",
                "Accept": "*/*"
            }
            for _ in self.hwlDict[hwid]['contents']:
                if not os.path.isdir("./hw_resources/"):
                    os.mkdir("./hw_resources/")
                if not os.path.isdir(f"./hw_resources/{hwid}/"):
                    os.mkdir(f"./hw_resources/{hwid}/")
                file=open(f"./hw_resources/{hwid}/"+_["code_id"]+".zip","wb")
                fileContent=requests.get("http://cdn.subject.ets100.com/made/"+_["url"],headers=cdnHeaders, timeout=10)
                fileContent.raise_for_status()
                fileContent=fileContent.content
                file.write(fileContent)
                file.close()