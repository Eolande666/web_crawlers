import os
"""发送请求"""
import requests
import re
import json
import time
#模拟浏览器：请求标头
headers={
    'Cookie':os.environ["TMALL_COOKIE"],
    'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0',
    'Referer':'https://detail.tmall.com/'
}
"""url=input()"""
# 请求 URL 和签名需从当前有效会话取得。
url=os.environ["TMALL_REQUEST_URL"]
data={
    'jsv':'2.7.4',
    'appKey':'12574478',
    't':'1740581653784',
    'sign':os.environ["TMALL_SIGN"],
    'api':'mtop.taobao.rate.detaillist.get',
    'v': '6.0',
    'isSec': '0',
    'ecode': '1',
    'timeout': '20000',
    'type': 'jsonp',
    'dataType': 'jsonp',
    'jsonpIncPrefix': 'pcdetail',
    'callback': 'mtopjsonppcdetail24',
    'data': '{"showTrueCount":false,"auctionNumId":"595237863327","pageNo":1,"pageSize":20,"rateType":"","searchImpr":"-8","orderType":"","expression":"","rateSrc":"pc_rate_list"}'
}
response=requests.get(url=url,params=data,headers=headers)
time.sleep(10)
"""获取数据"""
#获取相应的文本数据
text=response.text
"""解析数据"""
#提取json字符串数据
print(text)
"""info=re.findall('mtopjsonppcdetail24\((.*)',text)
#[0].replace(')','')
#json字符串转字典
json_data=json.loads(info)
#提取评论信息所在列表
for i in json_data['data']['ratelist']:
    feedback=i['feedback']
    print(feedback)
    break"""
response.close()