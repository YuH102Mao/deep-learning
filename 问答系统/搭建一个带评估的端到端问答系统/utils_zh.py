import json
import openai
from utils import *  # 假设你已经有了这个函数

# 产品信息字典（类别 -> 产品列表）
products = {
    "手机": [
        {"name": "SmartX ProPhone", "price": 899, "description": "6.1英寸显示屏，128GB存储，1200万像素双摄，5G"},
        {"name": "SmartX Mini", "price": 499, "description": "5.4英寸显示屏，64GB存储，800万像素摄像头，4G"}
    ],
    "相机与摄影": [
        {"name": "FotoSnap 单反相机", "price": 599, "description": "2400万像素，APS-C传感器，可换镜头，4K视频"},
        {"name": "FotoSnap 三脚架", "price": 79, "description": "轻便碳纤维，最大高度165cm"}
    ],
    "电视": [
        {"name": "CineView 4K电视", "price": 799, "description": "55英寸，4K UHD，HDR10，智能电视"},
        {"name": "CineView 8K电视", "price": 1999, "description": "65英寸，8K QLED，杜比全景声"}
    ],
    "电脑和笔记本": [
        {"name": "TechPro Ultrabook", "price": 1299, "description": "14英寸，i7处理器，16GB内存，512GB SSD"},
        {"name": "BlueWave 游戏本", "price": 1599, "description": "15.6英寸，Ryzen 7，RTX4060，16GB内存"}
    ]
}


def get_products_and_category():
    """
    返回一个包含所有产品及其类别的纯文本字符串，供 LLM 读取。
    """
    product_list = []
    for category, items in products.items():
        for item in items:
            product_list.append(f"类别：{category}，产品：{item['name']}")
    return "\n".join(product_list)


def find_category_and_product_only(user_input, products_and_category):
    """
    使用 LLM 从用户输入中抽取“类别”和“产品名称”，返回格式：
    “类别1:产品1;类别2:产品2;”
    """
    delimiter = "###"
    system_message = f"""
    你将获得一段用户服务对话。
    用户可能会询问某个类别的商品，或者直接说出商品名称。
    你的任务是根据提供的商品列表，从用户输入中提取出对应的“类别”和“产品名称”。

    商品列表如下：
    {products_and_category}

    请按照以下格式输出（每对用分号分隔）：
    <类别1>:<产品1>;<类别2>:<产品2>;...

    只输出上述格式的内容，不要输出任何其他解释或文字。
    如果用户输入中找不到任何匹配的商品，输出空字符串。
    """
    messages = [
        {'role': 'system', 'content': system_message},
        {'role': 'user', 'content': f"{delimiter}{user_input}{delimiter}"}
    ]
    response = get_completion_from_messages(messages)
    return response


def read_string_to_list(input_string):
    """
    将“类别:产品;类别:产品;...”格式的字符串转换为列表
    [('类别1', '产品1'), ('类别2', '产品2'), ...]
    """
    if not input_string or input_string.strip() == "":
        return []

    pairs = input_string.split(";")
    result = []
    for pair in pairs:
        pair = pair.strip()
        if not pair:
            continue
        if ":" in pair:
            category, product = pair.split(":", 1)
            result.append((category.strip(), product.strip()))
    return result


def generate_output_string(data_list):
    """
    根据 [(类别, 产品), ...] 列表，从产品字典中查找详细信息，
    生成供客服助手使用的商品信息字符串。
    """
    output = ""
    for category, product_name in data_list:
        # 在对应类别中查找产品
        items = products.get(category, [])
        found = False
        for item in items:
            if item["name"].lower() == product_name.lower():
                output += f"{item['name']}（{category}）：{item['description']}，价格：${item['price']}\n"
                found = True
                break
        if not found:
            output += f"未找到产品：{product_name}（类别：{category}）\n"
    return output.strip()