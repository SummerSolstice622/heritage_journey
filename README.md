# 生活记录 (Life Tracker)

一个集成了**世界遗产浏览器**、**基金净值查询**和**电影观影记录**的个人生活记录工具。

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

### 📊 指数统计分析 ✨
- 纳斯达克100、标普500、科技ETF等指数深度分析
- 历年/月度收益率统计
- 最大回撤、当前回撤显示
- 收盘点位走势图
- 快速时间范围选择（今年以来、最近1/3/5年）

### 🎬 电影观影记录 ✨
- 完整的观影记录管理
- TMDB电影搜索与添加
- **灵活的时间过滤**：支持按年/月/日精细过滤
- 快速过滤标签：本月、今年、上月、去年
- 观影统计分析：
  - 历年观影数量统计
  - 电影出品年代分布
  - 评分分布统计
- 观影记录Excel导出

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

# TMDB 配置（可选，用于电影搜索功能）
TMDB_API_KEY=your-tmdb-api-key
```

### 启动

```bash
# 一键启动
./start.sh

# 或分别启动
# 后端
cd backend
python -m uvicorn main:app --reload --port 5001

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
│   │   ├── yfinance_client.py  # ✨ 指数数据客户端
│   │   ├── services/       # 服务层
│   │   ├── config/         # 配置文件
│   │   └── ...
│   ├── heritage/           # 遗产模块
│   │   ├── services/       # 服务层
│   │   ├── db/             # 数据库层
│   │   └── ...
│   ├── movie/              # ✨ 电影观影模块（新增）
│   │   ├── tmdb_client.py  # TMDB API 客户端
│   │   ├── db/             # 数据库层
│   │   └── ...
│   ├── llm/                # LLM 模块
│   └── router/             # API 路由
│       ├── fund_router.py      # 包含指数API
│       ├── heritage_router.py  # 世界遗产API
│       ├── movie_router.py     # ✨ 电影API（新增）
│       └── llm_router.py       # LLM API
├── frontend/               # 前端代码
│   └── src/
│       ├── fund/           # 基金页面
│       │   └── IndexStats.vue  # ✨ 指数统计组件（新增）
│       ├── heritage/       # 遗产页面
│       └── movie/          # ✨ 电影观影页面（新增）
│           ├── MovieList.vue
│           └── Statistics.vue
└── ...
```

## 🔧 技术栈

### 后端
- **FastAPI** - 高性能异步 Web 框架
- **SQLite / Supabase** - 数据存储
- **httpx** - 异步 HTTP 客户端
- **yfinance** - ✨ Yahoo财务数据获取（指数统计）
- **requests** - HTTP 客户端
- **pandas** - 数据处理（指数统计、Excel导出）
- **MiniMax API** - AI 大模型服务
- **TMDB API** - ✨ 电影数据源

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 下一代前端构建工具
- **Element Plus** - Vue 3 组件库
- **Axios** - HTTP 客户端
- **ECharts** - ✨ 数据可视化（指数走势、观影统计图表）
- **Leaflet** - 地图库（世界遗产地图展示）

## 📖 API 文档

启动后端后访问：
- Swagger UI: http://localhost:5001/docs
- ReDoc: http://localhost:5001/redoc

## 📝 更新日志

### v2.0.0 (2026-02-08) ✨ 大版本更新
- 🎬 **新增电影观影模块**：完整的观影记录管理系统
  - TMDB电影搜索与添加
  - 灵活的年/月/日级别时间过滤
  - 快速时间过滤标签
  - 观影统计分析（历年、年代、评分分布）
  - Excel导出功能
- 📈 **新增基金指数统计功能**：专业的指数分析工具
  - 纳斯达克100、标普500、科技ETF等指数支持
  - 历年/月度收益率统计
  - 最大回撤、当前回撤计算
  - 收盘点位走势图
  - 快速时间范围选择
- 🎯 **改进观影时间过滤**：级联选择器，支持精细过滤
- 📊 **优化数据展示**：改用水平条形图，时间顺序排列
- ✨ **UI/UX优化**：快速标签、级联选择器等交互改进
- 🔧 **依赖更新**：新增yfinance、pandas等数据分析库

### v1.1.0 (2026-01)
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
