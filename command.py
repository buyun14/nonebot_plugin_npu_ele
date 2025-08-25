from nonebot import logger, require, on_command, get_plugin_config
from nonebot.adapters.onebot.v11 import Bot, Event, Message, MessageSegment, MessageEvent, GroupMessageEvent, \
    PrivateMessageEvent
from nonebot.params import CommandArg
from nonebot.rule import to_me
from nonebot.exception import MatcherException, ActionFailed

require("nonebot_plugin_waiter")
from nonebot_plugin_waiter import waiter, prompt
import os, json, traceback
from typing import List, Union
from .config import Config
from .electric import get_campus, get_building, get_room, get_electric_left

global_config = get_plugin_config(Config)


async def send_forward_msg(
        bot: Bot,
        event: MessageEvent,
        name: str,
        uin: str,
        user_message: List[MessageSegment],
):
    """发送合并转发消息"""
    def to_json(info: MessageSegment):
        return {
            "type": "node",
            "data": {"name": name, "uin": uin, "content": info},
        }

    messages = [to_json(info) for info in user_message]
    if isinstance(event, GroupMessageEvent):
        return await bot.call_api(
            "send_group_forward_msg", group_id=event.group_id, messages=messages
        )
    else:
        return await bot.call_api(
            "send_private_forward_msg", user_id=event.user_id, messages=messages
        )


# 电费查询命令
npu_electric = on_command("电费", rule=to_me(), aliases={"electric"}, priority=10, block=True)


@npu_electric.handle()
async def _(bot: Bot, event: Event, args: Message = CommandArg()):
    try:
        folder_path = os.path.join(os.path.dirname(__file__), 'data', event.get_user_id())
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
        
        if msg := args.extract_plain_text().strip():
            if msg == "查询":
                folder_path = os.path.join(os.path.dirname(__file__), 'data', event.get_user_id())
                electric_path = os.path.join(folder_path, 'electric.json')
                if os.path.exists(electric_path):
                    with open(electric_path, 'r', encoding='utf-8') as f:
                        electric_information = json.loads(f.read())
                    electric_left, information_all = await get_electric_left(electric_information['campus'],
                                                                             electric_information['building'],
                                                                             electric_information['room'])
                    await npu_electric.finish(f'{information_all}，当前剩余电量：{electric_left}')
                else:
                    await npu_electric.finish(f'暂未绑定宿舍\n请输入 电费绑定 进行绑定')
            elif msg == "绑定":
                try:
                    logger.info("绑定新的宿舍")
                    msg, campus_all = await get_campus()
                    await npu_electric.send("请选择校区：")
                    await npu_electric.send(msg)
                    if (campus_msg := await prompt("")) is None:
                        await npu_electric.finish("已超时，本次绑定结束")
                    
                    campus_input = campus_msg.extract_plain_text().strip()
                    if campus_input == "停止":
                        await npu_electric.finish("已停止，本次绑定结束")
                    
                    try:
                        campus_index = int(campus_input)
                        if campus_index < 0 or campus_index >= len(campus_all):
                            await npu_electric.finish(f"校区编号无效，请输入0-{len(campus_all)-1}之间的数字")
                        campus = campus_all[campus_index]['value']
                    except ValueError:
                        await npu_electric.finish("请输入有效的数字")
                    
                    folder_path = os.path.join(os.path.dirname(__file__), 'data', event.get_user_id())
                    msg_list, building_all = await get_building(campus)
                    msg_all = []
                    for msg in msg_list:
                        msg_all.append(MessageSegment.text(msg))
                    await npu_electric.send("请选择楼栋，输入停止可终止本次绑定")
                    await send_forward_msg(bot, event, (await bot.get_login_info())["nickname"], str(event.self_id), msg_all)
                    
                    if (building_msg := await prompt("")) is None:
                        await npu_electric.finish("已超时，本次绑定结束")
                    
                    building_input = building_msg.extract_plain_text().strip()
                    if building_input == "停止":
                        await npu_electric.finish("已停止，本次绑定结束")
                    
                    try:
                        building_index = int(building_input)
                        if building_index < 0 or building_index >= len(building_all):
                            await npu_electric.finish(f"楼栋编号无效，请输入0-{len(building_all)-1}之间的数字")
                        building = building_all[building_index]['value']
                    except ValueError:
                        await npu_electric.finish("请输入有效的数字")
                    
                    msg_list, room_all = await get_room(campus, building)
                    msg_all = []
                    for msg in msg_list:
                        msg_all.append(MessageSegment.text(msg))
                    await npu_electric.send("请选择房间，输入停止可终止本次绑定")
                    await send_forward_msg(bot, event, (await bot.get_login_info())["nickname"], str(event.self_id), msg_all)
                    
                    if (room_msg := await prompt("")) is None:
                        await npu_electric.finish("已超时，本次绑定结束")
                    
                    room_input = room_msg.extract_plain_text().strip()
                    if room_input == "停止":
                        await npu_electric.finish("已停止，本次绑定结束")
                    
                    try:
                        room_index = int(room_input)
                        if room_index < 0 or room_index >= len(room_all):
                            await npu_electric.finish(f"房间编号无效，请输入0-{len(room_all)-1}之间的数字")
                        room = room_all[room_index]['value']
                    except ValueError:
                        await npu_electric.finish("请输入有效的数字")
                    
                    data = {'campus': campus, 'building': building, 'room': room}
                    electric_left, information_all = await get_electric_left(campus, building, room)
                    
                    with open(os.path.join(folder_path, 'electric.json'), 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=4, ensure_ascii=False)
                    
                    await npu_electric.send(f'{information_all}，当前剩余电量：{electric_left}')
                    await npu_electric.finish(f"每天{global_config.npu_ele_check_hour}点会自动定时查询，电费小于{global_config.npu_ele_alert_threshold}时会自动提示充值")
                except Exception as e:
                    logger.error(f"绑定过程中出现错误: {e}")
                    await npu_electric.finish("绑定过程中出现错误，请重试")
            elif msg == "解绑":
                folder_path = os.path.join(os.path.dirname(__file__), 'data', event.get_user_id())
                electric_path = os.path.join(folder_path, 'electric.json')
                if os.path.exists(electric_path):
                    os.remove(electric_path)
                    await npu_electric.finish("已解除宿舍绑定")
                else:
                    await npu_electric.finish(f'暂未绑定宿舍\n请输入 电费绑定 进行绑定')
            else:
                await npu_electric.finish("请输入 电费绑定 进行绑定\n"
                                           "或者\n"
                                           "电费查询 进行电费查询\n"
                                           "电费解绑 解除绑定\n")
        else:
            await npu_electric.finish("请输入 电费绑定 进行绑定\n"
                                       "或者\n"
                                       "电费查询 进行电费查询\n"
                                       "电费解绑 解除绑定\n")
    except MatcherException:
        raise
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"出错了{e!r}\n堆栈信息:\n{error_trace}")
        if global_config.superusers:
            logger.info(f"发送错误日志给SUPERUSERS")
            for superuser in global_config.superusers:
                await bot.send_private_msg(user_id=int(superuser),
                                           message=MessageSegment.text(
                                               f"{event.get_user_id()}使用电费{args.extract_plain_text().strip()}发生错误\n{e!r}\n堆栈信息:\n{error_trace}"
                                           ) + MessageSegment.image(
                                               f"https://q.qlogo.cn/headimg_dl?dst_uin={event.get_user_id()}&spec=640"))
        await npu_electric.finish("出错了，请重试") 