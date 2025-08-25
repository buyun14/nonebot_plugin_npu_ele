import httpx

url = "https://yktapp.nwpu.edu.cn/jfdt/charge/feeitem/getThirdData"


async def get_campus():
    """获取校区列表"""
    data = {'feeitemid': '182', 'type': 'select', 'level': '0'}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            url=url,
            data=data
        )
        campus_all = response.json()['map']['data']
        msg = ""
        for i, campus in enumerate(campus_all):
            msg += str(i) + '  ' + campus['name'] + '\n'
        msg += f'选择校区，输入0-{len(campus_all)-1}的数字'
        return msg, campus_all


async def get_building(campus):
    """获取楼栋列表"""
    data = {'feeitemid': '182', 'type': 'select', 'level': '1', 'campus': campus}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            url=url,
            data=data
        )
        building_all = response.json()['map']['data']
        msg = ""
        count = 0
        msg_list = []
        for i, building in enumerate(building_all):
            count += 1
            msg += str(i) + '  ' + building['name'] + '\n'
            if count == 100:
                count = 0
                msg_list.append(msg)
                msg = ""
        if msg_list:
            msg += f'选择楼栋，输入0-{len(building_all)-1}的数字'
        else:
            msg += f'选择楼栋，输入0-{len(building_all)-1}的数字'
        msg_list.append(msg)
        return msg_list, building_all


async def get_room(campus, building):
    """获取房间列表"""
    data = {'feeitemid': '182', 'type': 'select', 'level': '2', 'campus': campus, 'building': building}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            url=url,
            data=data
        )
        room_all = response.json()['map']['data']
        msg = ""
        count = 0
        msg_list = []
        for i, room in enumerate(room_all):
            count += 1
            msg += str(i) + '  ' + room['name'] + '\n'
            if count == 100:
                count = 0
                msg_list.append(msg)
                msg = ""
        if msg_list:
            msg += f'选择房间，输入0-{len(room_all)-1}的数字'
        else:
            msg += f'选择房间，输入0-{len(room_all)-1}的数字'
        msg_list.append(msg)
        return msg_list, room_all


async def get_electric_left(campus, building, room):
    """获取电费余额"""
    data = {'feeitemid': '182', 'type': 'IEC', 'level': '3', 'campus': campus, 'building': building, 'room': room}
    async with httpx.AsyncClient() as client:
        response = await client.post(url=url, data=data)
        result = response.json()['map']
        return float(result['showData']['当前剩余电量']), f"{result['data']['campus']} {result['data']['building']} {result['data']['room']}" 