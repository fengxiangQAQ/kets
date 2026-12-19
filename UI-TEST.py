import ctk_kit as ctk
import ETSApi

# 初始化全局变量
user = None

def useropen():
    global user
    # 1. 获取输入框中的实际内容
    phone_str = phone.get()
    password_str = password.get()
    
    # 2. 修正赋值符号，实例化 User
    try:
        user = ETSApi.User(phone_str, password_str)
        print("登录成功！")
    except Exception as e:
        print(f"登录失败: {e}")

def Homeworklistopen():
    global user
    if user is None:
        print("请先登录！")
        return
        
    # 获取作业列表和解密后的名称
    a = user.get_homeworkList()
    name = user.decrypt_homework() 
    print(f"获取到的作业名称: {name}")
    
    # 3. 将获取到的数据更新到界面的表格中
    # 假设 name 是一个字符串或列表，这里将其转换为表格需要的字典格式
    if isinstance(name, list):
        # 如果是列表，例如 ['作业1', '作业2']
        table_data = [{"名称": item} for item in name]
    else:
        # 如果是单个字符串
        table_data = [{"名称": str(name)}]
        
    # 刷新表格数据 (假设你的 ctk.Table 有 set_rows 方法)
    table.set_rows(table_data)

# --- UI 布局部分 ---
app = ctk.App(title="登录", size=(600, 600), center="True", appearance="dark")
page = ctk.Frame(app)                       
panel = ctk.CTkFrame(page)                  
card = ctk.Card(app).pack(fill="x", padx=24, pady=(24, 12))

row1 = card.row(1)
# 注意：这里不能直接 .pack() 并赋值给变量，否则 phone 会变成 None
phone_entry = ctk.CTkEntry(row1, placeholder="用户名")
phone_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
phone = phone_entry # 为了兼容你原来的命名

row2 = card.row(2)
password_entry = ctk.CTkEntry(row2, placeholder="密码")
password_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
password = password_entry

row3 = card.row(3)
# 修正：调用函数要加括号
login = ctk.PrimaryButton(row3, "登录", command=useropen, width=96)
login.pack(side="right")

card1 = ctk.Card(app).pack(fill="x", padx=24, pady=(24, 12)) 
row4 = card1.row(1)
# 修正：调用函数要加括号
Homeworklist_btn = ctk.PrimaryButton(row4, "提取作业列表", command=Homeworklistopen, width=96)
Homeworklist_btn.pack(side="left")

card2 = ctk.Card(app, inside_title="作业列表")
card2.pack(fill="x", padx=24, pady=(24, 12))

table = ctk.Table(
    card2.body,
    ["名称"],
    max_visible_rows=6,
)
table.set_rows([
    {"名称": "暂无数据"},
])
table.pack(fill="x", padx=16, pady=(0, 12))

app.mainloop()