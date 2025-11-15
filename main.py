"""
读取Table.xls文件代码
"""
import aiohttp
import asyncio
import time
from tenacity import retry, stop_after_attempt, wait_fixed
def read_xls():
    path="Table.xls"
    results={}
    with open(path,'r',encoding='gbk') as f:
        first_line=next(f)
        for line in f:
            cleaned_line=line.strip()
            parts=cleaned_line.split()
            if(parts):
                #转化成小写
                stock_code=parts[0].lower()
                name=parts[1]
                industry=parts[2]
                code=stock_code[2:]
                results[code]={
                    "带前缀代码":stock_code,
                    "名称":name,
                    "对应行业":industry
                }
    print(results)
    return results
"""
获取实时数据
"""
@retry(
    stop=stop_after_attempt(3),  # 最多尝试3次
    wait=wait_fixed(2)  # 每次重试等待2秒
)
async def get_real_time_data(results):
    start_time=time.time()
    #存储股票代码信息
    code_information={}
    prefix_codes = [info["带前缀代码"] for info in results.values()]
    async with aiohttp.ClientSession() as session:
        for prefix_code in prefix_codes:
            url=f"http://qt.gtimg.cn/q={prefix_code}"
            headers={"user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36 Edg/142.0.0.0"}
            async with session.get(url,headers=headers) as res:
                content=await res.text()
                first_quotes=content.find('"')
                last_quotes=content.rfind('"')
                handle_content=content[first_quotes+1:last_quotes]
                parts = handle_content.split("~")
                if(parts):
                    name=parts[1]
                    code=parts[2]
                    now_money=parts[3]
                    percent_change=parts[32]
                    #换手率
                    turnovert_rate=parts[38]
                    #流通市值
                    free_float=parts[44]
                    code_information[code]={
                        "名称":name,
                        "代码":code,
                        "现价":now_money,
                        "涨幅":percent_change,
                        "换手率":turnovert_rate,
                        "流通市值":free_float
                    }
                    print(f"\n获取到股票: {name}({code}) - 现价:{now_money} 涨幅:{percent_change}% 换手率:{turnovert_rate}%")
    print(code_information)
    end_time=time.time()
    used_time=end_time-start_time
    print(f"花费时间: {used_time:.2f} 秒")
    return code_information
if __name__ == '__main__':
    results=read_xls()
    asyncio.run(get_real_time_data(results))