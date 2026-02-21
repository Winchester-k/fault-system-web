from sqlalchemy.orm import Session
from . import models
import re

def extract_keywords(text: str):
    """从文本中提取关键词"""
    if not text:
        return []
    # 提取中文词语
    keywords = re.findall(r'[\u4e00-\u9fff]{2,}', text)
    return keywords

def find_matching_templates(fault_reason, templates):
    """为故障原因查找匹配的回单模板"""
    matched_templates = []
    
    # 提取故障原因的所有实际故障原因字段
    fault_texts = []
    for col in ['col_f', 'col_g', 'col_h', 'col_i', 'col_j', 'col_k']:
        fault_text = getattr(fault_reason, col, '')
        if fault_text and fault_text.strip():
            fault_texts.append(fault_text.strip())
    
    if not fault_texts:
        return matched_templates
    
    # 组合所有故障原因文本
    combined_fault_text = ' '.join(fault_texts)
    fault_keywords = extract_keywords(combined_fault_text)
    
    for template in templates:
        template_text = template.template_b  # 故障场景/类型字段
        
        if not template_text:
            continue
        
        template_keywords = extract_keywords(template_text)
        
        # 检查是否有共同的关键词
        common_keywords = set(fault_keywords) & set(template_keywords)
        
        if common_keywords:
            matched_templates.append({
                'template': template,
                'matched_keywords': list(common_keywords)
            })
    
    return matched_templates

def search_fault(db: Session, keyword: str):
    """
    搜索故障原因和回单模板，并整合匹配结果
    """
    try:
        # 使用原始SQL查询
        from sqlalchemy import text
        
        # 搜索故障原因表
        fault_query = text("""
            SELECT * FROM fault_reason 
            WHERE instr(col_a, :keyword) > 0 
               OR instr(col_b, :keyword) > 0
               OR instr(col_c, :keyword) > 0
               OR instr(col_d, :keyword) > 0
               OR instr(col_e, :keyword) > 0
               OR instr(col_f, :keyword) > 0
               OR instr(col_g, :keyword) > 0
               OR instr(col_h, :keyword) > 0
               OR instr(col_i, :keyword) > 0
               OR instr(col_j, :keyword) > 0
               OR instr(col_k, :keyword) > 0
        """)
        
        fault_result = db.execute(fault_query, {"keyword": keyword}).fetchall()
        
        # 将结果转换为FaultReason对象
        fault_objects = []
        for row in fault_result:
            fault_objects.append(models.FaultReason(
                col_a=row[0], col_b=row[1], col_c=row[2], col_d=row[3], 
                col_e=row[4], col_f=row[5], col_g=row[6], col_h=row[7],
                col_i=row[8], col_j=row[9], col_k=row[10]
            ))
        
        # 搜索回单模板表
        template_query = text("""
            SELECT * FROM reply_template 
            WHERE instr(template_b, :keyword) > 0 
               OR instr(template_a, :keyword) > 0
               OR instr(template_c, :keyword) > 0
               OR instr(template_d, :keyword) > 0
               OR instr(template_e, :keyword) > 0
               OR instr(template_f, :keyword) > 0
        """)
        
        template_result = db.execute(template_query, {"keyword": keyword}).fetchall()
        
        # 将结果转换为ReplyTemplate对象
        template_objects = []
        for row in template_result:
            template_objects.append(models.ReplyTemplate(
                template_a=row[0], template_b=row[1], template_c=row[2],
                template_d=row[3], template_e=row[4], template_f=row[5]
            ))
        
        # 为每个故障原因查找匹配的模板
        integrated_results = []
        for fault in fault_objects:
            matched_templates = find_matching_templates(fault, template_objects)
            
            # 如果没有匹配到模板，尝试使用故障类别进行匹配
            if not matched_templates and fault.col_a:
                # 根据故障类别查找相关模板
                category_templates = []
                for template in template_objects:
                    if template.template_a and fault.col_a in template.template_a:
                        category_templates.append({
                            'template': template,
                            'matched_keywords': [fault.col_a]
                        })
                
                if category_templates:
                    matched_templates = category_templates
            
            integrated_results.append({
                'fault_reason': fault,
                'matched_templates': matched_templates
            })
        
        return integrated_results, template_objects
    except Exception as e:
        print(f"搜索出错: {str(e)}")
        # 返回空结果
        return [], []
