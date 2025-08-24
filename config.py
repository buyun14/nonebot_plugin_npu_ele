from pydantic import BaseModel


class Config(BaseModel):
    npu_ele_check_time: int = 30
    npu_ele_alert_threshold: int = 15
    npu_ele_check_hour: int = 12
    superusers: set[str] 