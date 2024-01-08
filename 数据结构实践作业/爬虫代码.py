import requests
from bs4 import BeautifulSoup
import pandas as pd


def get_url(n):
    '''
    【分页网址url采集】函数
    n：页数参数
    结果：得到一个分页网页的list
    '''
    lst = []
    for i in range(n):
        ui = "https://travel.qunar.com/p-cs299878-shanghai-jingdian-1-{}".format(i + 1)
        lst.append(ui)
    return lst


def get_data(ui, d_h, d_c):
    '''
    【数据采集】
    ui：数据信息网页
    d_h：user-agent信息
    d_c：cookies信息
    结果：得到数据的list，每条数据用dict存储
    '''
    ri = requests.get(ui, headers=d_h, cookies=d_c)
    print(ri)
    soup_i = BeautifulSoup(ri.text, 'lxml')
    ul = soup_i.find("ul", class_="list_item clrfix")
    lis = ul.find_all('li')
    lst = []
    for li in lis:
        dic = {}
        dic['景点名称'] = li.find('span', class_="cn_tit").text
        dic['攻略数量'] = li.find('div', class_="strategy_sum").text
        dic['评分'] = li.find('span', class_="total_star").span['style']
        dic['简介'] = li.find('div', class_="desbox").text
        dic['排名'] = li.find('span', class_="ranking_sum").text
        dic['经度'] = li['data-lng']
        dic['纬度'] = li['data-lat']
        dic['点评数量'] = li.find('div', class_="comment_sum").text
        dic['多少驴友来过'] = li.find('span', class_="comment_sum").span.text
        lst.append(dic)
    print(lst)
    return lst


if __name__ == "__main__":

    dic_heders = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.131 Safari/537.36 SLBrowser/8.0.1.5162 SLBChan/105'
    }

    dic_cookies = {}
    cookies = 'QN1=0000a38034fc57fa701845d3; qunar-assist={%22version%22:%2220211215173359.925%22%2C%22show%22:false%2C%22audio%22:false%2C%22speed%22:%22middle%22%2C%22zomm%22:1%2C%22cursor%22:false%2C%22pointer%22:false%2C%22bigtext%22:false%2C%22overead%22:false%2C%22readscreen%22:false%2C%22theme%22:%22default%22}; QN205=organic; QN277=organic; _vi=AEoH1QbzmIArpZCpRpFs_-0HVrYQDmqSN_l0mgTb8Uq3hcRLEIQs14tMwQZMAxzPOI-MMuO4WCtX81FT1HfqUYspy7wdtWQ2VXv0HmlYXHS6S_lu1HbI45VqmexO0WhqxlqyrM8yqYgi6LdIx1ddN5kM8sFriO3ENR-nQdCZt3i-; QN269=1F4C92687C9411EE93EBFA163E416ADA; Hm_lvt_c56a2b5278263aa647778d304009eafc=1699268613; fid=d2e3c2e6-67ae-4955-997f-745a1c7f495c; viewdist=299878-3; uld=1-299878-3-1699268799; JSESSIONID=F352996C449F22BF8AECD87ADA845306; QN267=01283747979f9ddadbb; Hm_lpvt_c56a2b5278263aa647778d304009eafc=1699268801; SECKEY_ABVK=YLU9ouRs89xNjZoT6RG/6xDk2c+bQjaVKzh1loJbE0c%3D; BMAP_SECKEY=LQDq_mxZPVRGRE_jw_6hjaGN-K5lqjPzHKuv7vVTVtvMHV5zDll5_YepWJE6TAZjUTuYd8Zt58pcAFF1nN41-cU0lLFWMecouQePicGLBhiCfqgsxGjNXFGpqagN5pXCPhegfFU_CUIECsIpZOXzDnmz4lK9F6NLGUHMh87gTuuxper7k_TFv4WR371sM2Yy; ariaDefaultTheme=null; ctt_june=1683616182042##iK3wWKjwWUPwawPwasvsERGDED3%2BX2fGVPaNaRHTX%3DasWDDOER0IVRkhE2GGiK3siK3saKjNVK3OVKD%3DWsXAaUPwaUvt; ctf_june=1683616182042##iK3wasjwawPwawPwas3OaDDOERWTXsPwXKvOa2iDVPXwa2fRWS3mXPX%3DWS3AiK3siK3saKjNVK3OVKD%3DWsX%2BawPwaUvt; cs_june=8f95a712ce91f52da75fed0c7beafa66b53c2d0fabe22722bc2fc1a55fced2f22c3c50072b248c2f6aee4fdd29441070523db8216e8807a0eb7639b77b06d74bb17c80df7eee7c02a9c1a6a5b97c11798d17a87d31ab405d45a7e6988efc87835a737ae180251ef5be23400b098dd8ca; QN271AC=register_pc; QN271SL=23c3dada6e25baaa7b6cc9e35cda446b; QN271RC=23c3dada6e25baaa7b6cc9e35cda446b; QN271=7aa19925-8730-40d4-8344-e6799a8ef063; _q=U.pglhddh9235; csrfToken=zlXfxvmtPbvnoAasVcmlYDJf6LqnRaMu; _s=s_SAUX7SIDDCWCKWJ7GO5IVHDZTU; _t=28430592; _v=NWAEQjQopLvnGHil-Mr8U6qqXqlARdKLrC5EjlGTYEmZn49KrIFKHWVqKUAvv5rndj1CGb4L6Jn8TzeIBiXV0AtVx8BCXv3G3-wnWDxlJLis6P94f04oMGgdncZSH-b9kBzPDTHGvyCacArXRr8yNC_kSRDRaBvrHUOH1Nt2U0tn; QN43=""; _i=""; QN42=%E5%8E%BB%E5%93%AA%E5%84%BF%E7%94%A8%E6%88%B7'
    cookies_lst = cookies.split("; ")
    for i in cookies_lst:
        dic_cookies[i.split("=")[0]] = i.split("=")[1]

    datalst = []
    errorlst = []
    for u in get_url(20):
        try:
            datalst.extend(get_data(u, dic_heders, dic_cookies))
            print('数据采集成功，共采集数据{}条'.format(len(datalst)))
        except:
            errorlst.append(u)
            print('数据采集失败，网址为：', u)

    df = pd.DataFrame(datalst)
    df['经度'] = df['经度'].astype('float')
    df['纬度'] = df['纬度'].astype('float')
    df['点评数量'] = df['点评数量'].astype('int')
    df['攻略数量'] = df['攻略数量'].astype('int')
    df['评分'] = df['评分'].str.split(":").str[-1].str.replace("%", "").astype("float")
    df['多少驴友来过'] = df['多少驴友来过'].str.replace("%", "").astype('float') / 100
    df['排名'] = df[df['排名'] != ""]['排名'].str.split("第").str[-1].astype('int')

    df.to_excel('去哪儿网数据爬取.xlsx', index=False)

