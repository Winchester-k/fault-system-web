# 故障原因查询系统 - 部署包

## 项目概述
这是一个故障原因查询系统的完整部署包，包含前端、后端和数据库文件。系统支持外网访问和微信内使用。

## 文件结构
```
cangku/
├── backend/                    # 后端代码
│   ├── app/                   # FastAPI应用
│   │   ├── main.py           # FastAPI主程序
│   │   ├── database.py       # 数据库配置
│   │   ├── models.py         # 数据模型
│   │   └── crud.py           # CRUD操作
│   ├── data_import/          # 数据导入脚本
│   │   ├── import_fault_reason.py
│   │   ├── import_reply_template.py
│   │   ├── 故障原因四级分类规范手册.csv
│   │   └── 详细处理说明标准化回单模板.csv
│   └── requirements.txt      # Python依赖
├── frontend/                  # 前端代码
│   ├── public/               # 静态文件
│   │   ├── index.html       # 主页面（已优化中国移动蓝色）
│   │   └── script.js        # 前端逻辑
│   ├── server.py            # Python HTTP服务器
│   └── package.json         # Node.js依赖（备用）
└── data/                     # 数据目录（空，部署时自动创建）
```

## 系统特点
1. **中国移动蓝色主题**：页面使用中国移动标准蓝色 (#005BAC)
2. **微信友好**：优化移动端显示，支持微信分享
3. **关键词优化**：提示关键词已按用户要求调整
4. **颜色协调**：整体颜色柔和舒适，避免同色问题
5. **数据完整**：包含最新的故障原因和回单模板数据

## 快速部署指南

### 方案一：国内云服务部署（推荐）

#### 第1步：上传到GitHub
1. 将整个 `cangku` 文件夹内容上传到GitHub仓库
2. 确保仓库为公开（便于平台访问）

#### 第2步：部署后端到腾讯云云函数
1. 登录腾讯云控制台
2. 进入"云函数SCF"
3. 新建函数，上传 `backend` 目录为ZIP包
4. 配置环境变量：`DATABASE_URL=sqlite:///tmp/fault.db`
5. 创建API网关触发器
6. 获取API地址

#### 第3步：部署前端到腾讯云Webify
1. 进入"Web应用托管 Webify"
2. 新建应用，关联GitHub仓库
3. 输出目录：`frontend/public`
4. 设置环境变量：API地址
5. 获取访问地址

#### 第4步：测试验证
1. 访问前端URL
2. 测试搜索功能
3. 微信内测试

### 方案二：传统服务器部署

#### 第1步：服务器准备
```bash
# 安装Python和依赖
cd backend
pip install -r requirements.txt

# 导入数据
python data_import/import_fault_reason.py
python data_import/import_reply_template.py
```

#### 第2步：启动后端
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 第3步：启动前端
```bash
cd frontend
python server.py
```

#### 第4步：访问系统
- 后端API: http://服务器IP:8000
- 前端界面: http://服务器IP:3000

## 数据更新方法

### 方法一：替换CSV文件（推荐）
1. 更新 `backend/data_import/` 目录下的CSV文件
2. 重新运行数据导入脚本
3. 重启后端服务

### 方法二：直接数据库操作
1. 使用SQLite工具操作 `data/fault.db`
2. 执行SQL语句更新数据

## 微信优化配置

### 分享配置
系统已配置微信分享信息：
- 标题：一线回单规范 故障原因查询系统
- 描述：输入故障原因关键字，快速查询四级分类和回单模板
- 图片：需要上传 `logo.png` 到前端目录

### 移动端优化
- 响应式设计，适配各种手机屏幕
- 触摸友好的按钮和输入框
- 快速加载，优化性能

## 技术支持
- 系统版本：v1.0
- 最后更新：2026年2月21日
- 技术支持：内部部署调测系统

## 注意事项
1. 部署前请确保服务器/云函数有Python 3.7+环境
2. 国内部署建议使用国内云服务，访问速度更快
3. 微信分享需要HTTPS，请配置SSL证书
4. 定期备份数据库文件

## 故障排除
1. **前端无法连接后端**：检查API地址配置
2. **搜索无结果**：检查CSV文件编码和格式
3. **微信分享不显示**：检查OG标签配置和图片URL
4. **访问速度慢**：使用CDN加速静态资源