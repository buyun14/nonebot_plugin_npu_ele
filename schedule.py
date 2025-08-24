from nonebot import logger, require, get_plugin_config
from nonebot.adapters.onebot.v11 import Bot, MessageSegment
from nonebot.exception import MatcherException, ActionFailed
import os, json, traceback, asyncio, random, httpx
from .config import Config
from .electric import get_electric_left

global_config = get_plugin_config(Config)

require("nonebot_plugin_apscheduler")
from nonebot_plugin_apscheduler import scheduler


def get_bot() -> Bot:
    """获取机器人实例"""
    from nonebot import get_bot
    return get_bot()


async def check_electric(qq, bot):
    """检查单个用户的电费"""
    try:
        sleep_time = random.uniform(0, global_config.npu_ele_check_time * 60)
        await asyncio.sleep(sleep_time)
        electric_path = os.path.join(os.path.dirname(__file__), 'data', qq, 'electric.json')
        with open(electric_path, 'r', encoding='utf-8') as f:
            electric_information = json.loads(f.read())
        electric_left, information_all = await get_electric_left(electric_information['campus'], electric_information['building'],
                                                electric_information['room'])
        logger.info(f'{qq}电费还剩{electric_left}')
        if electric_left < global_config.npu_ele_alert_threshold:
            logger.info(f'{qq}电费小于{global_config.npu_ele_alert_threshold}，推送消息')
            await bot.send_private_msg(user_id=int(qq),
                                       message=f"{information_all}，电费不足{global_config.npu_ele_alert_threshold}，当前电费{electric_left}，请及时缴纳\n若不想收到提醒消息，可发送 电费解绑 进行解除绑定")
    except ActionFailed as e:
        logger.error(e.__dict__['info']['message'])
        folder_path = os.path.join(os.path.dirname(__file__), 'data', qq)
        if "发送失败，请先添加对方为好友" in e.__dict__['info']['message']:
            logger.info("对方已不是好友，删除该文件夹")
            for file_name in os.listdir(folder_path):
                file_path = os.path.join(folder_path, file_name)
                if os.path.isfile(file_path):
                    os.remove(file_path)
    except (httpx.TimeoutException, httpx.ReadTimeout, httpx.ConnectTimeout):
        logger.error(f"{qq}的检测check_electric定时任务Timeout")
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"定时任务出现错误{e!r}\n堆栈信息:\n{error_trace}")
        if global_config.superusers:
            logger.info(f"发送错误日志给SUPERUSERS")
            for superuser in global_config.superusers:
                await bot.send_private_msg(
                    user_id=int(superuser),
                    message=MessageSegment.text(
                        f"{qq}的检测check_electric定时任务 发生错误\n{e!r}\n堆栈信息:\n{error_trace}"
                    ) + MessageSegment.image(
                        f"https://q.qlogo.cn/headimg_dl?dst_uin={qq}&spec=640"
                    )
                )


@scheduler.scheduled_job("cron", hour=global_config.npu_ele_check_hour, id="check_power")
async def check_electric_scheduled():
    """定时检查电费任务"""
    bot: Bot = get_bot()
    try:
        logger.info('检查宿舍电费')
        qq_all = []
        data_folder_path = os.path.join(os.path.dirname(__file__), 'data')
        if os.path.exists(data_folder_path):
            qq_all = [f for f in os.listdir(data_folder_path) if
                      os.path.exists(os.path.join(data_folder_path, f, 'electric.json'))]
            if qq_all:
                logger.info(f"已绑定宿舍的全部QQ号：{qq_all}")
            else:
                logger.info("没有账号绑定")
        else:
            logger.info("没有data文件夹")
        tasks = [asyncio.create_task(check_electric(qq, bot)) for qq in qq_all]
        await asyncio.gather(*tasks)
        logger.info(f"本次电费检测完毕")
    except MatcherException:
        raise
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"定时任务出现错误{e!r}\n堆栈信息:\n{error_trace}")
        if global_config.superusers:
            logger.info(f"发送错误日志给SUPERUSERS")
            for superuser in global_config.superusers:
                await bot.send_private_msg(
                    user_id=int(superuser),
                    message=MessageSegment.text(
                        f"check_electric_scheduled定时任务 发生错误\n{e!r}\n堆栈信息:\n{error_trace}"
                    )
                ) 