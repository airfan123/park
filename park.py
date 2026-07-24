import re
import time
from datetime import datetime, timedelta

import requests


# 查询地址
url = "http://scanpay.tdzntech.com/scanpay/qrcode/dopayment?payScene=0&openId=&parkCode=TDZN/101231P8195&plateNum=%E8%8B%8FMDE0829&channelId=38&cloudCodePay=bolink"


# 推送地址
push_urls = [
    "https://push.showdoc.com.cn/server/api/push/94f76ca0d0a89d6e3ce38183a7943f329b05b450946c8a45a1487b09982fcde7",
    "https://push.showdoc.com.cn/server/api/push/58b82705d3230a1e42558992a78ae06b1a7d927ce012538aec76049f0f41a025"
]


# 当前日期
today = ""


# 各提醒等级最后推送时间
last_push_time = {
    "90": None,
    "120": None,
    "150": None
}



def parse_minutes(use_time):
    """
    停车时长转换为分钟
    支持：
    1小时20分
    40分
    2小时
    """

    hour = 0
    minute = 0


    m = re.search(r"(\d+)小时", use_time)

    if m:
        hour = int(m.group(1))


    m = re.search(r"(\d+)分", use_time)

    if m:
        minute = int(m.group(1))


    return hour * 60 + minute




def push(title, content):
    """
    推送消息
    """

    data = {
        "title": title,
        "content": content
    }


    for push_url in push_urls:

        try:

            r = requests.post(
                push_url,
                data=data,
                timeout=15
            )


            print(
                "推送成功",
                r.status_code
            )


        except Exception as e:

            print(
                "推送失败:",
                e
            )




def query_use_time():
    """
    查询停车时间
    """

    res = requests.get(
        url,
        timeout=15
    )


    result = re.search(
        r'<div id="useTimeDesc".*?>(.*?)</div>',
        res.text,
        re.S
    )


    if result:

        return result.group(1).strip()


    return None




def can_push(level, now):
    """
    判断某个提醒等级
    是否允许再次推送

    间隔2小时
    """

    last = last_push_time[level]


    # 从未推送
    if last is None:

        return True



    diff = (
        now - last
    ).total_seconds()



    # 7200秒 = 2小时

    if diff >= 7200:

        return True


    return False




# =========================
# 主循环
# =========================

while True:


    # 服务器时间慢8小时，自动修正
    now = datetime.now() + timedelta(hours=0)



    # 日期

    current_date = now.strftime("%Y-%m-%d")



    # 每天重置

    if today != current_date:


        today = current_date


        last_push_time = {

            "90": None,
            "120": None,
            "150": None

        }


        print(
            "新的一天，状态已重置"
        )




    # 09:00~21:00运行

    if not (9 <= now.hour < 21):


        print(
            now.strftime("%Y-%m-%d %H:%M:%S"),
            "非工作时间"
        )


        time.sleep(60)

        continue




    try:


        print(
            now.strftime("%Y-%m-%d %H:%M:%S"),
            "开始查询"
        )



        use_time = query_use_time()



        if use_time:


            print(
                "停车时长:",
                use_time
            )



            minutes = parse_minutes(use_time)



            print(
                "转换分钟:",
                minutes
            )



            # 三个提醒等级
            # 1小时30分钟
            # 2小时
            # 2小时30分钟

            levels = [

                (90, "90"),

                (120, "120"),

                (150, "150")

            ]



            for limit, level in levels:



                if minutes >= limit:



                    if can_push(level, now):


                        push(
                            "停车时长提醒",
                            f"当前停车时长：{use_time}\n"
                            f"系统时间：{now.strftime('%Y-%m-%d %H:%M:%S')}"
                            "当天1小时30分钟,2小时，2小时30分钟提醒1次"
                        )



                        last_push_time[level] = now



                        print(
                            f"{limit}分钟提醒已发送"
                        )


                    else:


                        print(
                            f"{limit}分钟提醒2小时内已发送"
                        )



                else:


                    print(
                        f"未达到{limit}分钟"
                    )



        else:


            print(
                "未获取停车时间"
            )




    except Exception as e:


        print(
            "查询异常:",
            e
        )



    # 每60秒查询一次

    time.sleep(60)
