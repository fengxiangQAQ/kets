import ctk_kit as ctk
import ETSApi
user = None
name = None
def useropen():
     phone_str = phone.get()
     password_str = password.get()
     user=ETSApi.User(phone_str,password_str)
def Homeworklistopen():
    a=user.get_homeworkList()
    name= user.decrypt_homework()
app = ctk.App(title="登录", size=(600, 600), center="True", appearance="dark")
page = ctk.Frame(app)                       # 透明，只负责摆位置
panel = ctk.CTkFrame(page)                  # 主题底色
card = ctk.Card(app).pack(fill="x", padx=24, pady=(24, 12))
row1 = card.row(1)
phone_entry = ctk.CTkEntry(row1, placeholder="用户名").pack(
    side="left", fill="x", expand=True, padx=(8, 0)
)
phone = phone_entry
row2 = card.row(2)
password_entry = ctk.CTkEntry(row2, placeholder="密码").pack(
    side="left", fill="x", expand=True, padx=(8, 0)
)
password = password_entry
row3 = card.row(3)
login = ctk.PrimaryButton(row3, "登录", command=lambda: print(user), width=96)
login.pack(side="right")
card1 = ctk.Card(app).pack(fill="x", padx=24, pady=(24, 12)) 
row4=card1.row(1)
Homeworklist = ctk.PrimaryButton(row4, "提取作业列表", command=lambda: print(name), width=96)
Homeworklist.pack(side="left")
card2 = ctk.Card(app, inside_title="作业列表")
card2.pack(fill="x", padx=24, pady=(24, 12))
table = ctk.Table(
    card2.body,
    ["名称"],
    max_visible_rows=6,
)
table.set_rows([
    {"名称": "1"},
    {"名称": "backup-02.zip"},
])
table.pack(fill="x", padx=16, pady=(0, 12))
app.mainloop()                              #关闭窗口的
