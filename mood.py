# Author: 萌音nya (Bilibili: https://space.bilibili.com/548945918)
# Repo:   https://github.com/mynya/jingjing-voice (非商业转载须附作者与仓库地址)
import re
names={'natural':'原声','comfort':'安慰','bright':'开心','cling':'撒娇','tease':'俏皮','sleep':'困倦'}
def choose(text,context='',style='auto',mode='clear'):
 if not isinstance(context,str) or len(context)>200 or not isinstance(text,str):raise ValueError('请检查正文，上文最多 200 字')
 if mode=='lite':return 'natural'
 if style in names:return style
 if style!='auto':raise ValueError('未知语气')
 def classify(s):
  s=re.sub(r'\s+','',s)
  if re.search('代码|参数|报错|接口|日志|版本号|安装包|会议纪要|操作步骤|服务器|编译|系统设置|说明书|错误码',s):return 'natural'
  if re.search('讨厌我|讨厌你|不开心|开心不起来|高兴不起来|别怕|别哭|不哭|辛苦|压力|委屈|难过|难受|伤心|害怕|焦虑|心疼|撑不住|没考好|没通过|失败|分手|失去|生病|失眠|不舒服|很累|好累|累坏|累死|糟糕|崩溃|好烦|搞砸|陪着你|没关系|慢慢来|不用急|别着急|安慰|抱抱你|心情不好|想哭',s):return 'comfort'
  if re.search('不困|睡不着|不想睡|不许睡|没睡意|不想撒娇|不想开玩笑',s):return 'natural'
  if re.search('晚安|好困|困了|困死|想睡|犯困|睡觉|睡吧|刚睡醒|睡眼|睡前|半夜|深夜|打哈欠|迷迷糊糊|被窝',s):return 'sleep'
  if re.search('吃醋|才没有|才没|嘴硬|逗你|逗我|开玩笑|偷偷|哼|调侃|坏蛋|打趣|耍赖|别的女|夸别|夸.*大肥鱼|才怪|就这[？?]|可真行|还好意思|你猜|才不会|根本没在听',s):return 'tease'
  if re.search('留在我身边|撒娇|陪陪我|陪我|想你|想我|好不好嘛|抱抱|抱一抱|亲亲|不许走|别走|别急着走|舍不得|再待|再赖|人家|嘛[。！~～？…]*$',s):return 'cling'
  if re.search('太好|太棒|好棒|开心|高兴|惊喜|恭喜|成功|赢了|赢啦|过了[！!]|通过了|录取|升职|中奖|拿到|好消息|终于|好耶|哈哈|好厉害|太厉害|好消息|庆祝|约会|放假|好久不见|回来啦',s):return 'bright'
  return None
 body=classify(text)
 ctx=classify(context[-200:])
 if body=='natural':return body
 if ctx=='comfort' and body in (None,'tease','bright') and not re.search('好消息|恭喜|成功',text):return 'comfort'
 return body or ctx or ('bright' if re.search('[!！]{2,}',text) else 'natural')


