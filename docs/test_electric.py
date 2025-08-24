#!/usr/bin/env python3
"""
电费查询功能测试脚本
"""

import asyncio
import sys
import os

# 添加插件路径到sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'nonebot_plugin_npu_ele'))

from electric import get_campus, get_building, get_room, get_electric_left


async def test_electric_functions():
    """测试电费相关功能"""
    print("开始测试电费查询功能...")
    
    try:
        # 测试获取校区列表
        print("\n1. 测试获取校区列表...")
        campus_msg, campus_all = await get_campus()
        print(f"校区列表获取成功，共{len(campus_all)}个校区")
        print("前3个校区:")
        for i, campus in enumerate(campus_all[:3]):
            print(f"  {i}: {campus['name']}")
        
        if campus_all:
            # 测试获取楼栋列表
            print(f"\n2. 测试获取楼栋列表（校区: {campus_all[0]['name']}）...")
            building_msg_list, building_all = await get_building(campus_all[0]['value'])
            print(f"楼栋列表获取成功，共{len(building_all)}个楼栋")
            print("前3个楼栋:")
            for i, building in enumerate(building_all[:3]):
                print(f"  {i}: {building['name']}")
            
            if building_all:
                # 测试获取房间列表
                print(f"\n3. 测试获取房间列表（楼栋: {building_all[0]['name']}）...")
                room_msg_list, room_all = await get_room(campus_all[0]['value'], building_all[0]['value'])
                print(f"房间列表获取成功，共{len(room_all)}个房间")
                print("前3个房间:")
                for i, room in enumerate(room_all[:3]):
                    print(f"  {i}: {room['name']}")
                
                if room_all:
                    # 测试获取电费余额
                    print(f"\n4. 测试获取电费余额（房间: {room_all[0]['name']}）...")
                    try:
                        electric_left, information = await get_electric_left(
                            campus_all[0]['value'], 
                            building_all[0]['value'], 
                            room_all[0]['value']
                        )
                        print(f"电费查询成功: {information}，当前剩余电量: {electric_left}")
                    except Exception as e:
                        print(f"电费查询失败: {e}")
                        print("这可能是正常的，因为测试房间可能没有电费数据")
        
        print("\n✅ 所有测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_electric_functions()) 