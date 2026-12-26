import ctk_kit as ctk
import ETSApi
import json
import os

# 初始化全局变量
user = None


def useropen():
    global user
    # 1. 获取输入框中的实际内容
    phone_str = phone.get()
    password_str = password.get()

    # 2. 实例化 User
    try:
        user = ETSApi.User(phone_str, password_str)
        print("登录成功")
    except Exception as e:
        print(f"登录失败: {e}")


def Homeworklistopen():
    global user
    if user is None:
        print("请先登录！")
        return

    # 获取作业列表和解密后的名称
    hw_dict = user.get_homeWorkList(status="2")
    set_ids = list(hw_dict.keys())
    print("所有作业ID:", set_ids)

    # 取第一个作业的ID
    hwid = set_ids[0]

    user.save_homeWork(hwid)
    print(f"作业 {hwid} 已保存到 ./hw_resources/{hwid}/")

    decrypted = user.decrypt_homeWork(hwid)
    name = hw_dict[hwid]["name"]
    print(f"获取到的作业名称: {decrypted}")

    # ============ PART B：三问五答（st2/content.json）============
    base_dir = os.path.dirname(os.path.abspath(__file__))
    filepath = os.path.join(base_dir, "hw_resources", hwid, "st2", "content.json")
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    qs = data["info"]["question"]

    ask_answers = []   # 三问：考生该问出口的句子（std 首条标准答案）
    ans_answers = []   # 五答：考生该作答的句子（std 首条标准答案）

    for q in qs:
        std = q.get("std", [])
        ref = std[0]["value"] if std else ""
        if q.get("role") == "a":
            ask_answers.append(ref)
        elif q.get("role") == "b":
            ans_answers.append(ref)

    print("三问（考生提问）答案：")
    for i, t in enumerate(ask_answers, 1):
        print(i, ".", t)
    print("五答（考生作答）答案：")
    for i, t in enumerate(ans_answers, 1):
        print(i, ".", t)

    # ============ PART C：看图复述（st3/content.json）============
    base_dir1 = os.path.dirname(os.path.abspath(__file__))
    filepath1 = os.path.join(base_dir1, "hw_resources", hwid, "st3", "content.json")
    with open(filepath1, "r", encoding="utf-8") as f:
        data1 = json.load(f)

    std = data1["info"].get("std", [])
    part_c_answers = []   # 标准复述范文
    for s in std:
        ref = s.get("value", "")
        if ref:
            part_c_answers.append(ref)

    topic = data1["info"].get("topic", "")
    keypoint = data1["info"].get("keypoint", "").split("</br>")
    print("标题：", topic)
    print("标准答案共", len(part_c_answers), "个版本：")
    for i, t in enumerate(part_c_answers, 1):
        print(i, ".", t)
    print("得分要点：")
    for i, k in enumerate([x for x in keypoint if x.strip()], 1):
        print(i, ".", k)

    # ============ 填充表格（key 必须与表格列名一字不差，每张表只 set_rows 一次）============
    # table  列名 = "三问答案"
    table.set_rows([{"三问答案": item} for item in ask_answers] or [{"三问答案": "暂无数据"}])
    # table2 列名 = "五答答案"
    table2.set_rows([{"五答答案": item} for item in ans_answers] or [{"五答答案": "暂无数据"}])
    # PART C 改用可换行、可滚动的多行文本框，避免长范文被截断
    part_c_box.configure(state="normal")
    part_c_box.delete("1.0", "end")
    if part_c_answers:
        text = ""
        for i, t in enumerate(part_c_answers, 1):
            text += f"【范文{i}】\n{t}\n\n"
        part_c_box.insert("1.0", text)
    else:
        part_c_box.insert("1.0", "暂无数据")


# --- UI 布局部分 ---
app = ctk.App(title="登录", size=(600, 1000), center="True", appearance="dark")
page = ctk.Frame(app)
panel = ctk.CTkFrame(page)
card = ctk.Card(app).pack(fill="x", padx=24, pady=(24, 12))

row1 = card.row(1)
phone_entry = ctk.CTkEntry(row1, placeholder="用户名")
phone_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
phone = phone_entry

row2 = card.row(2)
password_entry = ctk.CTkEntry(row2, placeholder="密码")
password_entry.pack(side="left", fill="x", expand=True, padx=(8, 0))
password = password_entry

row3 = card.row(3)
login = ctk.PrimaryButton(row3, "登录", command=useropen, width=96)
login.pack(side="right")

Homeworklist_btn = ctk.PrimaryButton(row3, "提取作业", command=Homeworklistopen, width=96)
Homeworklist_btn.pack(side="left")

card2 = ctk.Card(app, inside_title="partB")
card2.pack(fill="x", padx=24, pady=(24, 12))

table = ctk.Table(
    card2.body,
    ["三问答案"],
    max_visible_rows=6,
)
table.set_rows([
    {"三问答案": "暂无数据"},
])
table2 = ctk.Table(
    card2.body,
    ["五答答案"],
    max_visible_rows=6,
)
table2.set_rows([
    {"五答答案": "暂无数据"},
])
table.pack(fill="x", padx=16, pady=(0, 12))
table2.pack(fill="x", padx=16, pady=(0, 12))

card3 = ctk.Card(app, inside_title="partC")
card3.pack(fill="x", padx=24, pady=(24, 12))

# PART C 改用 CTkTextbox：wrap="word" 自动换行 + 自带滚动，长范文可完整显示
# height 控制可见高度（像素），想更高就加大这个数
part_c_box = ctk.CTkTextbox(
    card3.body,
    wrap="word",
    height=360,
)
part_c_box.insert("1.0", "暂无数据")
part_c_box.pack(fill="x", padx=16, pady=(0, 12))

app.mainloop()
