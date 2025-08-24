from nonebot.plugin import PluginMetadata
from .config import Config

__plugin_meta__ = PluginMetadata(
    name="西工大翱翔门户电费查询",
    description="西工大翱翔门户电费查询插件，支持宿舍电费查询、绑定、解绑和自动监控",
    usage="https://github.com/qllokirin/nonebot-plugin-npu-ele/blob/master/README.md",
    type="application",
    homepage="https://github.com/qllokirin/nonebot-plugin-npu-ele",
    supported_adapters={"~onebot.v11"},
    config=Config,
)

from . import command
from . import schedule 