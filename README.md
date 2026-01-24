# 世界遗产浏览器 🌍

一个快速搭建的 Vue3 前端 + Python Flask 后端的世界遗产展示网站。

## 功能特性

✨ **核心功能**
- 📱 展示 1248 处世界遗产完整列表
- 🔍 按国家过滤和关键词搜索
- ✓ 勾选"已到访"并自动保存
- 📊 实时统计已到访数量
- 🌐 多语言支持（中英对照）

## 技术栈

### 后端
- **Python 3.9**
- **Flask** - REST API 服务
- **SQLite3** - 数据库
- **openpyxl** - Excel 数据导入

### 前端
- **Vue 3** - 现代 UI 框架
- **Vite** - 快速开发工具
- **Axios** - HTTP 客户端

## 项目结构

```
heritage/
├── app.py                    # Flask 后端应用
├── import_data.py            # 数据导入脚本
├── heritage.db               # SQLite 数据库（运行后生成）
├── whc-sites-2025.xlsx       # 原始数据源
├── start.sh                  # 启动脚本
├── frontend/                 # Vue3 前端
│   ├── src/
│   │   ├── App.vue          # 主应用组件
│   │   ├── api.js           # API 调用
│   │   ├── style.css        # 全局样式
│   │   ├── main.js          # 入口文件
│   │   └── components/
│   │       └── SiteCard.vue  # 遗产卡片组件
│   ├── index.html           # HTML 模板
│   ├── vite.config.js       # Vite 配置
│   └── package.json         # 依赖列表
└── README.md
```

## 快速开始

### 前置要求
- Python 3.9+
- Node.js 18+ 和 npm

### 自动启动（推荐）

```bash
cd /Users/wangchao/Downloads/heritage
bash start.sh
```

### 手动启动

**1. 导入数据（首次运行）**
```bash
cd /Users/wangchao/Downloads/heritage
/Users/wangchao/Downloads/heritage/.venv/bin/python import_data.py
```

**2. 启动后端**
```bash
cd /Users/wangchao/Downloads/heritage
/Users/wangchao/Downloads/heritage/.venv/bin/python app.py
```

**3. 启动前端（新终端）**
```bash
cd /Users/wangchao/Downloads/heritage/frontend
npm run dev
```

然后打开浏览器访问：**http://localhost:5173**

## API 文档

### 获取遗产列表
```
GET /api/sites?country=&search=&page=1&limit=20
```

### 获取所有国家
```
GET /api/countries
```

### 更新遗产到访状态
```
PUT /api/sites/<id>/visited
Body: { "visited": true/false }
```

### 获取已到访列表
```
GET /api/visited?page=1&limit=20
```

### 获取统计信息
```
GET /api/stats
```

## 数据库模式

```sql
CREATE TABLE heritage_sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    unique_number INTEGER,
    name_en TEXT NOT NULL,
    name_zh TEXT,
    short_description_en TEXT,
    short_description_zh TEXT,
    country_en TEXT,
    country_zh TEXT,
    category TEXT,
    date_inscribed INTEGER,
    longitude REAL,
    latitude REAL,
    area_hectares REAL,
    criteria_txt TEXT,
    danger INTEGER DEFAULT 0,
    secondary_dates TEXT,
    date_end INTEGER,
    danger_list TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE heritage_visits (
    unique_number INTEGER PRIMARY KEY,
    visit_date TEXT
);
```

## 使用指南

### 浏览遗产
1. 在"浏览全部"标签页查看所有遗产
2. 使用右侧的"按国家过滤"下拉菜单选择特定国家
3. 输入关键词进行搜索

### 标记已到访
1. 在遗产卡片右上角点击 ☆ 按钮
2. 按钮会变成绿色的 ✓，表示已标记
3. 标记会自动保存到数据库

### 查看已到访
1. 点击顶部的"我的到访"标签页
2. 查看所有标记为已到访的遗产
3. 可以点击绿色 ✓ 取消标记

## 扩展建议

📝 **计划中的功能**
- [ ] 地图展示遗产地理位置
- [ ] 导出已到访列表（PDF/Excel）
- [ ] 用户账户系统和云同步
- [ ] 添加用户评论和照片上传
- [ ] 统计信息仪表板
- [ ] 遗产详细信息页面
- [ ] 移动端响应式优化
- [ ] 黑暗模式主题

## 数据来源

数据来自 **UNESCO 世界遗产列表** (2025年)
- 包含 1248 处世界遗产
- 覆盖 172 个国家和地区
- 包含文化遗产、自然遗产和混合遗产

## 许可证

MIT License - 自由使用和修改

## 作者

Created with ❤️ for heritage enthusiasts

---

**提示**：首次运行时会自动从 Excel 文件导入所有数据到 SQLite 数据库，后续运行直接使用数据库，无需重新导入。
