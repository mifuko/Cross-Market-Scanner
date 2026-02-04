import requests
import pandas as pd
import re
import os


def load_all_funds():
    url = "https://fund.eastmoney.com/js/fundcode_search.js"
    r = requests.get(url, timeout=10)
    r.encoding = "utf-8"

    m = re.search(r"var r = (\[.*\]);", r.text, re.S)
    if not m:
        raise RuntimeError("未解析到基金数据")

    data = eval(m.group(1))

    df = pd.DataFrame(data)
    df = df.iloc[:, :5]
    df.columns = ["基金代码", "基金名称", "拼音", "基金类型", "扩展字段"]

    return df


def search_by_keyword(keyword):
    df = load_all_funds()
    print("总基金数:", len(df))

    result = df[df["基金名称"].str.contains(keyword, na=False)].copy()
    print("命中数:", len(result))

    result["基金详情页URL"] = (
        "https://fund.eastmoney.com/" + result["基金代码"] + ".html"
    )
    result["基金档案URL"] = (
        "https://fund.eastmoney.com/f10/jbgk_" + result["基金代码"] + ".html"
    )

    return result


if __name__ == "__main__":
    keyword = input("请输入关键词：").strip()

    df = search_by_keyword(keyword)

    filename = f"{keyword}_list.csv"
    save_path = os.path.abspath(filename)

    df.to_csv(save_path, index=False, encoding="utf-8-sig")

    print("CSV 已生成：")
    print(save_path)