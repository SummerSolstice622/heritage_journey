# 生活记录 (Life Tracker)

一个集成了**世界遗产浏览器**和**基金净值查询**功能的个人生活记录工具。

## ✨ 功能特性

### 🏛️ 世界遗产浏览器
- 浏览全球 1,200+ 处世界遗产
- 支持按国家、类别、年份等多维度筛选
- 标记已到访的遗产，记录访问日期
- 国家统计视图，查看各国遗产分布
- **🤖 AI 助手**：点击"了解更多"获取遗产详细介绍、交通信息等

### 📈 基金净值查询
- 场内基金（ETF）净值查询
- 场外基金（含 LOF）净值查询
- 支持多指数筛选：纳斯达克100、标普500、沪深300、中证500 等
- 收益率排序：近1月、3月、6月、1年
- 自定义时间段收益率计算
- 导出 Excel 功能

## 🚀 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- pnpm（推荐）或 npm

### 安装

```bash
# 克隆项目
git clone https://github.com/your-repo/life_tracker.git
cd life_tracker

# 一键安装（推荐）
./setup.sh

# 或手动安装
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端
cd ../frontend
pnpm install
```

### 配置

创建 `.env` 文件：

```env
# 数据库配置
DB_TYPE=sqlite
DB_PATH=./life_track.db

# LLM 配置（可选，用于 AI 助手功能）
LLM_MODEL_NAME=MiniMax-M2.1
LLM_API_KEY=your-api-key
```

### 启动

```bash
# 一键启动
./start.sh

# 或分别启动
# 后端
cd backend
uvicorn main:app --reload --port 5001

# 前端
cd frontend
pnpm dev
```

访问 http://localhost:5173

## 📁 项目结构

```
life_tracker/
├── backend/                # 后端代码
│   ├── common/             # 公共模块（日志等）
│   ├── fund/               # 基金模块
│   │   ├── services/       # 服务层
│   │   ├── config/         # 配置文件
│   │   └── ...
│   ├── heritage/           # 遗产模块
│   │   ├── services/       # 服务层
│   │   ├── db/             # 数据库层
│   │   └── ...
│   ├── llm/                # LLM 模块
│   └── router/             # API 路由
├── frontend/               # 前端代码
│   └── src/
│       ├── fund/           # 基金页面
│       └── heritage/       # 遗产页面
└── ...
```

## 🔧 技术栈

### 后端
- **FastAPI** - 高性能异步 Web 框架
- **SQLite / Supabase** - 数据存储
- **httpx** - 异步 HTTP 客户端
- **MiniMax API** - AI 大模型服务

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Element Plus** - Vue 3 组件库
- **Axios** - HTTP 客户端

## 📖 API 文档

启动后端后访问：
- Swagger UI: http://localhost:5001/docs
- ReDoc: http://localhost:5001/redoc

## 📝 更新日志

### v1.1.0 (2025-01)
- ✨ 新增 AI 助手功能，可询问遗产详情
- ✨ 新增国内指数支持（沪深300、中证500 等）
- 🎨 优化界面设计，更清爽的配色方案
- ♻️ 重构后端架构，拆分服务层
- 📝 新增日志模块

### v1.0.0 (2024-12)
- 🎉 初始版本发布
- 世界遗产浏览器功能
- 基金净值查询功能

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
