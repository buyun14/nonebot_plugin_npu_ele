# nonebot-plugin-npu-ele 安装指南

## 📋 项目概述

`nonebot-plugin-npu-ele` 是从原 `nonebot-plugin-npu` 项目中提取的电费查询功能模块，专门用于西工大翱翔门户的电费查询、绑定、解绑和自动监控。

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- NoneBot2 2.3.3+
- OneBot V11 适配器

### 2. 安装方式

#### 方式一：本地开发安装

```bash
# 克隆项目
git clone <repository-url>
cd nonebot-plugin-npu-ele

# 安装依赖
pip install -e .
```

#### 方式二：从源码安装

```bash
# 直接安装
pip install git+<repository-url>
```

### 3. 配置插件

在 NoneBot2 项目的 `pyproject.toml` 中添加：

```toml
[tool.nonebot]
plugins = ["nonebot-plugin-npu-ele"]
```

### 4. 环境变量配置

在 `.env` 或 `.env.prod` 文件中添加：

```env
# 电费检测间隔时间（分钟）
npu_ele_check_time=30

# 电费不足提醒阈值
npu_ele_alert_threshold=15

# 定时检测时间（小时）
npu_ele_check_hour=12

# 超级用户列表（用于错误通知）
SUPERUSERS=["your_qq_number"]
```

## 🎯 功能特性

### 核心功能

1. **电费查询** - 实时查询宿舍电费余额
2. **宿舍绑定** - 交互式绑定宿舍信息
3. **宿舍解绑** - 解除宿舍绑定
4. **自动监控** - 定时检测电费，不足时自动提醒

### 命令列表

| 命令 | 功能 | 示例 |
|------|------|------|
| `/电费` | 显示功能菜单 | `/电费` |
| `/电费查询` | 查询当前电费 | `/电费查询` |
| `/电费绑定` | 绑定宿舍 | `/电费绑定` |
| `/电费解绑` | 解除绑定 | `/电费解绑` |

## 🔧 开发说明

### 项目结构

```
nonebot-plugin-npu-ele/
├── nonebot_plugin_npu_ele/
│   ├── __init__.py          # 插件入口
│   ├── config.py            # 配置类
│   ├── electric.py          # 电费查询核心功能
│   ├── command.py           # 命令处理
│   └── schedule.py          # 定时任务
├── pyproject.toml           # 项目配置
├── README.md               # 项目说明
├── LICENSE                 # 许可证
└── test_electric.py        # 测试脚本
```

### 核心模块说明

#### electric.py
- `get_campus()` - 获取校区列表
- `get_building(campus)` - 获取楼栋列表
- `get_room(campus, building)` - 获取房间列表
- `get_electric_left(campus, building, room)` - 获取电费余额

#### command.py
- 处理用户命令
- 实现交互式宿舍绑定流程
- 错误处理和日志记录

#### schedule.py
- 定时任务调度
- 电费监控和自动提醒
- 异常处理和通知

## 🧪 测试

运行测试脚本验证功能：

```bash
python test_electric.py
```

## 📝 注意事项

1. **网络连接**：需要能够访问西工大校园网或VPN
2. **数据存储**：用户数据存储在 `data/` 目录下
3. **权限要求**：需要配置 `SUPERUSERS` 用于错误通知
4. **定时任务**：默认每天12点执行电费检测

## 🐛 故障排除

### 常见问题

1. **无法获取校区列表**
   - 检查网络连接
   - 确认能够访问西工大校园网

2. **电费查询失败**
   - 确认宿舍信息正确
   - 检查房间是否有电费数据

3. **定时任务不执行**
   - 检查 `nonebot-plugin-apscheduler` 是否正确安装
   - 确认配置参数正确

### 日志查看

插件运行日志会输出到 NoneBot2 的日志系统中，可以通过以下方式查看：

```python
from nonebot import logger

logger.info("电费查询成功")
logger.error("电费查询失败")
```

## 📞 技术支持

如遇到问题，请：

1. 查看日志文件
2. 检查配置文件
3. 确认网络连接
4. 提交 Issue 到项目仓库

## 📄 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE) 文件。 