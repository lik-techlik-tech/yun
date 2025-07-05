import json
import requests
import warnings
import urllib3

from tools.utils import chessId_get_data, equipId_get_data, job_get_background_sf, race_get_background_sf

# 忽略 InsecureRequestWarning
warnings.filterwarnings('ignore', category=urllib3.exceptions.InsecureRequestWarning)

mode2_d = {
    "24f": 10005,
    "254": 10010,
    "256": 10013,
    "260": 10022,
    "266": 10029,
    "267": 10023,
    "268": 10030,
    "26f": 10036,
    "271": 10038,
    "27b": 10048,
    "27c": 10049,
    "282": 10055,
    "284": 10057,
    "250": 10006,
    "251": 10007,
    "258": 10015,
    "259": 10016,
    "25b": 10017,
    "25e": 10020,
    "261": 10024,
    "263": 10026,
    "264": 10027,
    "272": 10039,
    "277": 10044,
    "278": 10045,
    "27f": 10052,
    "24e": 10004,
    "255": 10012,
    "26a": 10032,
    "26c": 10033,
    "26d": 10034,
    "26e": 10035,
    "270": 10037,
    "275": 10042,
    "276": 10043,
    "279": 10046,
    "280": 10053,
    "281": 10054,
    "285": 10058,
    "24b": 10001,
    "24d": 10002,
    "24c": 10003,
    "252": 10008,
    "253": 10009,
    "257": 10014,
    "262": 10025,
    "273": 10040,
    "27d": 10050,
    "27e": 10051,
    "283": 10056,
    "287": 10060,
    "288": 10061,
    "25c": 10018,
    "25f": 10021,
    "265": 10028,
    "269": 10031,
    "274": 10041,
    "27a": 10047,
    "286": 10059,
    "289": 10062,
}

def hex_decrypt(hex_str:str):
    """解密函数"""
    num = int(hex_str, 16)
    return num + 9538
def hex_encrypt(dec_num:int):
    """加密函数"""
    original = dec_num - 9538
    return format(original, '03x')  # 转为三位小写，补前导零
def hex_decrypt2(hex_str:str):
    """解密函数"""
    #没啥规律 所以直接写死
    return mode2_d[hex_str]
def hex_encrypt2(dec_num:int):
    """加密函数"""
    key = next(k for k, v in mode2_d.items() if v == dec_num)
    return key  # 转为三位小写，补前导零
def tft_decrypt_to_list(tft_hexstr='023142ed2ff2f42e930c2fe2f731f000TFTSet14'):
    '''
    解密tft小队字符串 返回英雄id列表
    :return: int
    '''
    hexstr = tft_hexstr[2:-8].strip()
    #将hexstr 3个为一个词 分割
    id_list = [hexstr[i:i+3] for i in range(0, len(hexstr), 3) if hexstr[i:i+3]!="000"]
    id_list = [hex_decrypt(item) for item in id_list]
    return id_list
def tft_encrypt_to_str(id_list=list):
    '''
    解密tft小队字符串 返回英雄id列表
    :return: int
    '''
    hexstr_start="02"
    hexstr_end = "TFTSet14"
    # id_list 补足10个成员 补足的都用000填充后面的成员
    hex_list=[ ]
    for item in id_list:
        if item==10348:
            item=11356
        hex_list.append(hex_encrypt(item))
    #补足10个成员
    target_length = 10
    fill_value = "000"
    missing_elements = target_length - len(hex_list)
    # 使用 extend() 方法补充
    hex_list.extend([fill_value] * missing_elements)
    hexstr=hexstr_start+"".join(hex_list)+hexstr_end
    return hexstr
def tft_decrypt_to_list2(tft_hexstr='0224f000000000000000000000000000TFTSet10'):
    '''
    解密tft小队字符串 返回英雄id列表
    :return: int
    '''
    hexstr = tft_hexstr[2:-8].strip()
    #将hexstr 3个为一个词 分割
    id_list = [hexstr[i:i+3] for i in range(0, len(hexstr), 3) if hexstr[i:i+3]!="000"]
    id_list = [hex_decrypt2(item) for item in id_list]

    return id_list
def tft_encrypt_to_str2(id_list=list):
    '''
    解密tft小队字符串 返回英雄id列表
    :return: int
    '''
    hexstr_start="02"
    hexstr_end = "TFTSet10"
    # id_list 补足10个成员 补足的都用000填充后面的成员
    hex_list=[ ]
    for item in id_list:

        hex_list.append(hex_encrypt2(item))

    #补足10个成员
    target_length = 10
    fill_value = "000"
    missing_elements = target_length - len(hex_list)
    # 使用 extend() 方法补充
    hex_list.extend([fill_value] * missing_elements)
    hexstr=hexstr_start+"".join(hex_list)+hexstr_end
    return hexstr
class TFT():#云顶攻略类 单列模式
    def __init__(self):
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36 Edg/108.0.1462.42'}
        self.saiji = "s14"  # 赛季

        self.chess_list = self.get_chess()# 棋子资料
        self.equip_list = self.get_equip()# 装备资料
        self.race_list = self.get_race()# 羁绊资料
        self.job_list = self.get_job()  # 职业资料

        self.chess_list2 = self.get_chess(2)  # 棋子资料
        self.equip_list2 = self.get_equip(2)  # 装备资料

        self.race_list2 = self.get_race(2)  # 羁绊资料
        self.job_list2 = self.get_job(2)  # 职业资料

        self.strategy_list = self.get_strategy_list()  # 攻略列表 包含 所有的攻略成员
        self.strategy_list2 = self.get_strategy_list(2)

        self.strategy_list+=self.get_winning_list(1)  # 攻略列表 包含 所有的攻略成员
        self.strategy_list2+=self.get_winning_list(2)  # 攻略列表 包含 所有的攻略成员

    def maopao(self,list):  # 冒泡排序
        length = len(list)
        for i in range(length - 1):
            for j in range(length - i - 1):
                if int(list[j]['sortID']) > int(list[j + 1]['sortID']):
                    list[j], list[j + 1] = list[j + 1], list[j]
                    #print(list[j]['detail'])
        return list[::-1]#列表倒置
    def maopao2(self,list):  # 冒泡排序
        length = len(list)
        for i in range(length - 1):
            for j in range(length - i - 1):

                if int(list[j]['price']) > int(list[j + 1]['price']):
                    list[j], list[j + 1] = list[j + 1], list[j]

                    #print(list[j]['detail'])


        return list#列表倒置
    def guolv(self,l):
        list2=[]
        for item in l:
            if item["price"] == '0' or item["price"] == None or item["price"] == "":
                continue
            else:
                list2.append(item)
        return list2  # 列表倒置
    def get_winning_list(self,mode=1):

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36 Edg/108.0.1462.42',

        }
        if mode==1:

            datas = {"req_group":[{"req_alias":"lineup_group_list","is_return_source":0,"req_params":{"queue_id":"1100","tier_part":"2","time_type":"d"}}]}

        else:
            datas = {"req_group": [{"req_alias": "lineup_group_list", "is_return_source": 0,
                                    "req_params": {"queue_id": "6110", "tier_part": "255", "time_type": "d"}}]}

        res = requests.post(
            f"https://mlol.qt.qq.com/go/exploit/common_proxy",
            headers=headers, verify=False,data=json.dumps(datas))
        try:
            data_json=  res.json()
        except:
            return []
        __data_list=[]
        data_json=data_json["data"][0]["data"]["main_traits_data"]
        #排序
        data_json.sort(key=lambda x: x["info"]["list"][0]["avg_rank"], reverse=False)
        for i,item in enumerate(data_json):

            avg_rank=item["info"]["list"][0]["avg_rank"]
            #avg_rank_diff=item["info"]["list"][0]["avg_rank_diff"]
            core_chess=item["info"]["list"][0]["core_chess"]
            free_chess=item["info"]["list"][0]["free_chess"]
            assist_chess=item["info"]["list"][0]["assist_chess"]
            assist_chess_equip=item["info"]["list"][0]["assist_chess_equip"]
            main_c_chess_equip=item["info"]["list"][0]["main_c_chess_equip"]

            if mode==1:

                main_c_chess_name=str(self.chess_id_to_name(core_chess[0],mode))


            else:
                main_c_chess_name = str(self.chess_id_to_name2(core_chess[0], mode))




            d={}
            d["quality"]=avg_rank
            d["detail"]={}
            d['detail']['equipment_info']=""
            d['detail']['early_info'] = ""
            d['detail']['d_time'] = ""
            d['detail']['enemy_info'] = ""
            d['detail']['location_info'] = ""
            d['detail']['y21_early_heros'] = ""
            d['detail']['y21_metaphase_heros'] = ""
            d['detail']['hero_replace'] = ""


            d["detail"]["hero_location"]=[]

            chess_list = core_chess + free_chess
            if mode == 1:
                chess_list=[it for it in chess_list if self.chess_id_to_name(it,mode) is not None]
            else:
                #转换一下id
                chess_list=[it for it in chess_list if self.chess_id_to_name2(it, mode) is not None]
                chess_list = [self.chess_TFTID_to_chessId(it,mode) for it in chess_list ]

                assist_chess = [self.chess_TFTID_to_chessId(it,mode) for it in assist_chess ]

            chess_list=chess_list[:10] #最多10个
            d["detail"]["level_3_heros"] = ",".join([chess_list[0]] + assist_chess)
            for i_chess,item_chess in  enumerate(chess_list):
                _d_hero={}
                _d_hero["chess_type"]="hero"
                _d_hero["location"] = ""
                _d_hero["hero_id"]=item_chess


                if i_chess==0 :
                    _d_hero["equipment_id"]=",".join([str(self.equip_en_name_to_id(equip,mode)) for equip in main_c_chess_equip])
                elif item_chess in assist_chess:
                    _d_hero["equipment_id"] = ",".join([str(self.equip_en_name_to_id(equip, mode)) for equip in assist_chess_equip])
                else:
                    _d_hero["equipment_id"] = ""




                d["detail"]["hero_location"].append(_d_hero)

            d["detail"]["line_name"] = f"【{main_c_chess_name}】{self.get_job_and_race_name(d,mode)} "
            #print(d)
            __data_list.append(d)
        return __data_list
    def get_strategy_list(self,mode=1):#返回最新卡组列表包括攻略详情
        '''
        返回所有最新卡组的数据列表
        :return:
        '''
        if mode==1:
            res =requests.get(f"http://game.gtimg.cn/images/lol/act/tftzlkauto/json/lineupJson/{self.saiji}/6/lineup_detail_total.json",
                              headers=self.headers,verify=False)
        else:
            res = requests.get(
                f"http://game.gtimg.cn/images/lol/act/tftzlkauto/json/lineupJson/s14/6/6110/lineup_detail_total.json",
                headers=self.headers, verify=False)
        __data_list=self.maopao(json.loads(res.text)['lineup_list'])

        for i,item in enumerate(__data_list):
            __data_list[i]["detail"]=json.loads(item["detail"].replace("\n", "").replace("\r\n", ""), strict=False)

        return __data_list
    def get_chess(self,mode=1):#f获取所以棋子的资料，返回一个列表

        if mode == 1:

            res=requests.get(f"http://game.gtimg.cn/images/lol/act/img/tft/js/chess.js",headers=self.headers, verify=False)
        else:
            res = requests.get(f"http://game.gtimg.cn/images/lol/act/img/tft/js/15.10-2025.S14-6110/chess-6110.js", headers=self.headers,
                               verify=False)
        j=json.loads(res.text)
        j=j['data']
        j = self.maopao2(j)
        j = self.guolv(j)
        return j
    def get_equip(self,mode=1):#获取装资料返回一个列表

        if mode == 1:
            res=requests.get(f"http://game.gtimg.cn/images/lol/act/img/tft/js/equip.js",headers=self.headers, verify=False)
        else:

            res = requests.get(f"http://game.gtimg.cn/images/lol/act/img/tft/js/15.10-2025.S14-6110/equip-6110.js", headers=self.headers,
                               verify=False)
        j=json.loads(res.text)
        j=j['data']
        equip=[]


        # 排除项
        for XH,i in enumerate(j):

            #排除之前版本删除的装备
            #小件装备为89-97
            # if XH<78 :
            #     continue
            # 排除之前版本删除的装备  Form_zb.py  在这里改
            if i['isShow']=="0":
                continue
            equip.append(i)
        return equip
    def get_job(self,mode=1):#获取所有的职业 返回一个列表
        if mode == 1:
            res=requests.get(f'http://game.gtimg.cn/images/lol/act/img/tft/js/job.js',headers=self.headers, verify=False)
        else:
            res = requests.get(f'http://game.gtimg.cn/images/lol/act/img/tft/js/15.10-2025.S14-6110/job-6110.js', headers=self.headers,
                               verify=False)
        j=json.loads(res.text)#兼容模式
        j=j['data']
        return j
    def get_race(self,mode=1):#获取所有的羁绊种族 返回一个列表
        if mode == 1:
            res=requests.get(f'http://game.gtimg.cn/images/lol/act/img/tft/js/race.js',headers=self.headers, verify=False)
        else:
            res = requests.get(f'http://game.gtimg.cn/images/lol/act/img/tft/js/15.10-2025.S14-6110/race-6110.js', headers=self.headers,
                               verify=False)
        j=json.loads(res.text)
        j=j['data']
        return j
    def chess_id_to_name(self,id=0,mode=1):
        '''
        棋子id转名字
        :return:
        '''
        id=str(id)
        if mode==1:
            chess_list=self.chess_list
        else:
            chess_list = self.chess_list2
        for item in chess_list:
            if item["chessId"]==id:
                return item["displayName"]
        return None
    def chess_TFTID_to_chessId(self,id="",mode=1):
        '''
        棋子图片id转棋子id
        :return:
        '''

        if mode==1:
            chess_list=self.chess_list
        else:
            chess_list = self.chess_list2
        for item in chess_list:
            if item["TFTID"]==id:
                return item["chessId"]
        return None
    def chess_id_to_name2(self,id=0,mode=1):
        '''
        棋子id转名字
        :return:
        '''
        id=str(id)
        if mode==1:
            chess_list=self.chess_list
        else:
            chess_list = self.chess_list2
        for item in chess_list:
             if item["TFTID"] == id:
                return item["displayName"]
        return None
    def equip_en_name_to_id(self, en_name="", mode=1):
        '''
        装备英文名转id
        :return:
        '''
        if mode == 1:
            equip_list = self.equip_list
        else:
            equip_list = self.equip_list2
        for item in equip_list:

            if item["englishName"] == en_name:
                return item["equipId"]
        return 0
    def get_job_and_race_name(self,strategy=None,mode=1):
        '''
        根据羁绊和职业 生成一个命名
        :param strategy:
        :return:
        '''

        if strategy is None:
            return ""

        if mode == 1:
            chess_list = self.chess_list
            equip_list=self.equip_list

        else:
            chess_list = self.chess_list2
            equip_list = self.equip_list2

        hero_location=strategy['detail']['hero_location']

        job_list = []
        race_list = []
        for item in hero_location:
            #统计阵容里面的棋字 job和race的数量
            try:
                chess_data = chessId_get_data(chess_list, item['hero_id'])
                if chess_data is None:
                    continue
            except:
                continue
            try:
                job_list+=chess_data['jobIds'].split(',')
            except:
                pass
            try:
                race_list+=chess_data['raceIds'].split(',')
            except:
                pass
            # 看看装备里是否有转职和羁绊
            if item['equipment_id'] != '':
                for equi in item['equipment_id'].split(','):

                    # 将羁绊和职业数据存进容器
                    try:
                        equi_data = equipId_get_data(equip_list, equi)
                        if equi_data is None:  # 排除错误
                            continue
                        if equi_data['jobId'] != '0' and equi_data['jobId'] is not None:
                            job_list.append(equi_data['jobId'])
                    except:
                        pass
                    try:
                        if equi_data['raceId'] != '0' and equi_data['raceId'] is not None:
                            race_list.append(equi_data['raceId'])
                    except:
                        pass

        # 统计职业并按数量降序排序
        job_ss = sorted({}.fromkeys(job_list).keys(),
                        key=lambda x: job_list.count(x),
                        reverse=True)
        #去除空
        job_ss = [it for it in job_ss if it!=""]

        job_id = job_ss[0]
        job_num=job_list.count(job_id)
        try:
            job_txt=f"{job_num}{self.get_job_or_race_data(job_id,job_num,'job',mode)[2]['name']} "
        except:
            job_txt = ""

        # 统计种族并按数量降序排序
        race_ss = sorted({}.fromkeys(race_list).keys(),
                         key=lambda x: race_list.count(x),
                         reverse=True)
        # 去除空
        race_ss = [it for it in race_ss if it != ""]
        race_id = race_ss[0]
        race_num = race_list.count(race_id)

        try:
            race_txt = f"{race_num}{self.get_job_or_race_data(race_id, race_num, 'race', mode)[2]['name']} "
        except:
            race_txt=""

        if race_num>job_num:
            txt=f"{race_txt}{job_txt}"
        else:
            txt=f"{job_txt}{race_txt}"

        return txt
    def get_job_or_race_data(self,id=0,num=0,_type="job",mode=1):
        if mode == 1:

            race_list=self.race_list
            job_list=self.job_list
        else:

            race_list = self.race_list2
            job_list = self.job_list2

        if _type=="job":
            _data=job_get_background_sf(job_list, id,num)
        else:

            _data = race_get_background_sf(race_list, id,num)
        return _data


tft = TFT()
if __name__=="__main__":
    #mode=1

    # tft_hexstr = '0231d31431331230f31571a30b316000TFTSet14'
    # id_list = tft_decrypt_to_list(tft_hexstr)
    # tft_str = tft_encrypt_to_str(id_list)
    # name_list = [tft.chess_id_to_name(item) for item in id_list]
    # print("解密:", id_list, "=", name_list, "\n加密:", tft_str, "\n测试结果:", tft_str == tft_hexstr)
    #
    # [print(tft.strategy_list2[x]['detail']["line_name"]) for x in range(len(tft.strategy_list2))]


    #mode=2
    tft = TFT()
    tft_hexstr = '0224f25425626026726826f27127b27cTFTSet10'
    id_list = tft_decrypt_to_list2(tft_hexstr)
    tft_str = tft_encrypt_to_str2(id_list)
    name_list = [tft.chess_id_to_name2(item,2) for item in id_list]
    print("解密:", id_list, "=", name_list,"\n原始:", tft_hexstr, "\n加密:", tft_str, "\n测试结果:", tft_str == tft_hexstr)

    #[print(tft.strategy_list2[x]['detail']["line_name"]) for x in range(len(tft.strategy_list2))]


