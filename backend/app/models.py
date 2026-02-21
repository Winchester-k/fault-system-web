from sqlalchemy import Column, Integer, String, Text
from .database import Base

class FaultReason(Base):
    __tablename__ = "fault_reason"

    id = Column(Integer, primary_key=True, index=True)
    col_a = Column(String)  # 故障原因类别
    col_b = Column(String)  # 故障原因细分一
    col_c = Column(String)  # 故障原因细分二
    col_d = Column(String)  # 处理措施
    col_e = Column(String)  # 专业
    col_f = Column(String)  # 实际故障原因1
    col_g = Column(String)  # 实际故障原因2
    col_h = Column(String)  # 实际故障原因3
    col_i = Column(String)  # 实际故障原因4
    col_j = Column(String)  # 实际故障原因5
    col_k = Column(String)  # 实际故障原因6

class ReplyTemplate(Base):
    __tablename__ = "reply_template"

    id = Column(Integer, primary_key=True, index=True)
    template_a = Column(String)  # 专业分类
    template_b = Column(String)  # 故障场景/类型
    template_c = Column(String)  # 遗留隐患说明
    template_d = Column(Text)    # 填写模板
    template_e = Column(String)  # 填写要点
    template_f = Column(Text)    # 原始示例内容