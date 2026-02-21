import pandas as pd
import sys
import os
from sqlalchemy import create_engine

# 添加父目录到路径，以便导入app模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine
from app.models import FaultReason, Base

def import_fault_reason_data(csv_file_path: str):
    """
    导入故障原因CSV数据到数据库
    """
    try:
        # 读取CSV文件，尝试多种编码
        print(f"正在读取CSV文件: {csv_file_path}")
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig', 'latin1']
        df = None
        
        for encoding in encodings:
            try:
                print(f"尝试编码: {encoding}")
                df = pd.read_csv(csv_file_path, encoding=encoding)
                print(f"使用 {encoding} 编码读取成功")
                break
            except UnicodeDecodeError:
                continue
        
        if df is None:
            raise ValueError(f"无法读取CSV文件，尝试了所有编码: {encodings}")
        
        # 显示数据基本信息
        print(f"数据形状: {df.shape}")
        print(f"列名: {list(df.columns)}")
        print(f"前5行数据:")
        print(df.head())
        
        # 检查列数，确保有足够的列
        if df.shape[1] < 11:
            print(f"警告: CSV文件只有{df.shape[1]}列，但需要至少11列")
            # 添加缺失的列
            for i in range(df.shape[1], 12):
                df[f'col_{chr(ord("A")+i)}'] = ""
        
        # 重命名列
        column_mapping = {}
        for i, col in enumerate(df.columns[:11]):
            column_mapping[col] = f'col_{chr(ord("a")+i)}'
        
        df.rename(columns=column_mapping, inplace=True)
        
        # 确保有所有需要的列
        required_columns = ['col_a', 'col_b', 'col_c', 'col_d', 'col_e', 
                           'col_f', 'col_g', 'col_h', 'col_i', 'col_j', 'col_k']
        
        for col in required_columns:
            if col not in df.columns:
                df[col] = ""
        
        # 只保留需要的列
        df = df[required_columns]
        
        # 清理数据：将NaN替换为空字符串
        df = df.fillna("")
        
        # 创建数据库表（如果不存在）
        Base.metadata.create_all(bind=engine)
        
        # 导入数据到数据库
        print("正在导入数据到数据库...")
        df.to_sql("fault_reason", engine, if_exists="replace", index=False)
        
        print(f"成功导入 {len(df)} 条故障原因数据")
        
        # 验证导入的数据
        with engine.connect() as conn:
            from sqlalchemy import text
            result = conn.execute(text("SELECT COUNT(*) FROM fault_reason")).fetchone()
            print(f"数据库中的记录数: {result[0]}")
            
        return True
        
    except Exception as e:
        print(f"导入数据时出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # CSV文件路径 - 从backend目录向上两级到根目录
    csv_file = "../故障原因四级分类规范手册.csv"
    
    if not os.path.exists(csv_file):
        # 尝试另一种路径
        csv_file = "../../故障原因四级分类规范手册.csv"
        if not os.path.exists(csv_file):
            print(f"错误: CSV文件不存在: {csv_file}")
            print("请确保CSV文件在项目根目录中")
            print(f"当前工作目录: {os.getcwd()}")
            sys.exit(1)
    
    success = import_fault_reason_data(csv_file)
    
    if success:
        print("故障原因数据导入完成！")
    else:
        print("故障原因数据导入失败！")
        sys.exit(1)
