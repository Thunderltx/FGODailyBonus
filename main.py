import os
import traceback
import time
import mytime
import fgourl
from user import user
from daily_log import DailyLog, game_day

userIds = os.environ['userIds'].split(',')
authKeys = os.environ['authKeys'].split(',')
secretKeys = os.environ['secretKeys'].split(',')

userNums = len(userIds)
authKeyNums = len(authKeys)
secretKeyNums = len(secretKeys)

fgourl.ver_code_ = os.environ['verCode']
fgourl.TelegramBotToken = os.environ['TGBotToken']
fgourl.TelegramAdminId = os.environ['TGAdminId']
fgourl.github_token_ = os.environ['GithubToken']
fgourl.github_name_ = os.environ['GithubName']
UA = os.environ['UserAgent']
if UA != 'nullvalue':
    fgourl.user_agent_ = UA


def main():
    log = DailyLog(fgourl.github_name_, fgourl.github_token_, mytime.GetNowTime())
    if log.already_done():
        print('本游戏日已有成功签到记录，跳过登录')
        return
    fgourl.SendMessageToAdmin(f'铛铛铛( \`д´) *{mytime.GetNowTimeHour()}点* 了')
    if userNums == authKeyNums and userNums == secretKeyNums:
        fgourl.ReadConf()
        fgourl.gameData()
        print(f'待签到: {userNums}个')
        res = '【登录信息】\n'
        pending = '签到结果待确认，请检查 Actions 运行记录'
        if game_day(mytime.GetNowTime()) != log.path:
            raise RuntimeError('已跨越游戏日，请重新运行')
        log.write(pending)
        failures = 0
        for i in range(userNums):
            try:
                instance = user(userIds[i], authKeys[i], secretKeys[i])
                time.sleep(3)
                if game_day(mytime.GetNowTime()) != log.path:
                    raise RuntimeError('已跨越游戏日，请重新运行')
                res += instance.topLogin()
                time.sleep(2)
                instance.topHome()
                time.sleep(2)
            except Exception as ex:
                failures += 1
                print(f'{i}th user login failed: {ex}')
                traceback.print_exc()

        log.write(res + (pending if failures else ''))
        fgourl.SendMessageToAdmin(res)
        if failures:
            raise RuntimeError('部分登录结果待确认，请检查当天日志')
    else:
        raise RuntimeError('账号密码数量不匹配')


if __name__ == '__main__':
    main()
