from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from . import crud, models
from .database import SessionLocal, engine, get_db

# 创建数据库表
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="故障原因查询系统", description="故障原因查询系统API")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "故障原因查询系统API", "version": "1.0.0"}

@app.get("/search")
def search(keyword: str, db: Session = Depends(get_db)):
    """
    搜索故障原因和回单模板（整合版本）
    - **keyword**: 搜索关键字
    """
    if not keyword or len(keyword.strip()) == 0:
        raise HTTPException(status_code=400, detail="搜索关键字不能为空")
    
    integrated_results, all_templates = crud.search_fault(db, keyword.strip())
    
    # 格式化整合结果
    fault_formatted = []
    for result in integrated_results:
        fault = result['fault_reason']
        matched_templates = result['matched_templates']
        
        # 格式化故障原因
        fault_data = {
            "A": fault.col_a if fault.col_a else "",
            "B": fault.col_b if fault.col_b else "",
            "C": fault.col_c if fault.col_c else "",
            "D": fault.col_d if fault.col_d else "",
            "专业": fault.col_e if fault.col_e else "",
            "实际故障原因1": fault.col_f if fault.col_f else "",
            "实际故障原因2": fault.col_g if fault.col_g else "",
            "实际故障原因3": fault.col_h if fault.col_h else "",
            "实际故障原因4": fault.col_i if fault.col_i else "",
            "实际故障原因5": fault.col_j if fault.col_j else "",
            "实际故障原因6": fault.col_k if fault.col_k else "",
            "matched_templates": []
        }
        
        # 格式化匹配的模板
        for match in matched_templates:
            template = match['template']
            fault_data["matched_templates"].append({
                "专业分类": template.template_a if template.template_a else "",
                "故障场景/类型": template.template_b if template.template_b else "",
                "遗留隐患说明": template.template_c if template.template_c else "",
                "填写模板": template.template_d if template.template_d else "",
                "填写要点": template.template_e if template.template_e else "",
                "匹配关键词": match['matched_keywords']
            })
        
        fault_formatted.append(fault_data)
    
    # 格式化所有模板结果（用于右侧显示，但前端将不再显示右侧）
    template_formatted = []
    for template in all_templates:
        template_formatted.append({
            "专业分类": template.template_a if template.template_a else "",
            "故障场景/类型": template.template_b if template.template_b else "",
            "遗留隐患说明": template.template_c if template.template_c else "",
            "填写模板": template.template_d if template.template_d else "",
            "填写要点": template.template_e if template.template_e else "",
            "原始示例内容": template.template_f if template.template_f else ""
        })
    
    return {
        "keyword": keyword,
        "fault_count": len(integrated_results),
        "template_count": len(all_templates),
        "fault_reason": fault_formatted,
        "reply_template": template_formatted,
        "integrated": True  # 标记为整合版本
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "fault-reason-search-system"}