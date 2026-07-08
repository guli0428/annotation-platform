# 🤖 智能数据标注与知识库管理平台

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![Vue3](https://img.shields.io/badge/Vue-3.4+-brightgreen.svg)
![Element Plus](https://img.shields.io/badge/Element%20Plus-2.14+-blue.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📋 项目简介

面向AI模型训练的数据全流程管理平台，支持数据采集、清洗、标注、审核与导出，帮助数据科学家高效构建高质量训练数据集。

**核心价值：**
- 🎯 一站式数据生命周期管理
- ⚡ 提升标注效率 300%
- 📊 实时质量监控与统计
- 🔒 基于角色的权限控制

---

## 🛠️ 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端框架 | Vue3 | 3.4+ |
| UI组件库 | Element Plus | 2.14+ |
| 图表库 | ECharts | 5.4+ |
| 构建工具 | Vite | 5.0+ |
| 后端框架 | Flask | 2.0+ |
| 认证方式 | JWT | - |
| ORM | SQLAlchemy | - |
| 数据库 | MySQL | 8.0+ |
| 数据清洗 | PySpark | - |
| 爬虫框架 | Scrapy | - |

---

## ✨ 核心功能

| 模块 | 功能 | 说明 |
|------|------|------|
| 数据管理 | 增删改查、批量导入(CSV/JSON)、条件导出(CSV) | 完整的数据生命周期管理 |
| 任务管理 | 创建任务、分配标注员、进度跟踪 | 支持多任务并行 |
| 标注工作台 | 文本标注、快捷键操作、任务领取 | 面向标注员的高效工具 |
| 审核管理 | 标注质量审核、一致性统计 | 保障数据质量 |
| 仪表盘 | 数据统计、状态分布饼图、趋势折线图 | 实时监控项目进展 |
| 操作日志 | 记录所有写操作、支持筛选与导出 | 安全审计与追溯 |

---

## 🚀 快速启动

### 1. 环境准备

```sql
-- 创建MySQL数据库
CREATE DATABASE annotation_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 后端启动

```bash
cd backend

# 创建虚拟环境（首次运行）
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python app.py
```

后端服务将在 `http://localhost:5000` 运行

### 3. 前端启动

```bash
cd admin-frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端页面将在 `http://localhost:5173` 运行

---

## 🔐 默认账号

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | 123456 | 系统初始化时自动创建 |
| 标注员 | annotator1 | 123456 | 需管理员手动创建或自行注册 |

---

## 📁 项目结构

```
annotation-platform/
├── backend/                    # Flask后端
│   ├── controllers/            # REST API控制器
│   │   ├── auth_controller.py  # 认证接口
│   │   ├── data_controller.py  # 数据管理接口
│   │   ├── task_controller.py  # 任务管理接口
│   │   ├── annotation_controller.py  # 标注接口
│   │   └── log_controller.py   # 日志接口
│   ├── services/               # 业务逻辑层
│   │   ├── auth_service.py     # 认证服务
│   │   ├── data_service.py     # 数据服务
│   │   ├── task_service.py     # 任务服务
│   │   └── annotation_service.py   # 标注服务
│   ├── models.py               # SQLAlchemy数据模型
│   ├── utils/                  # 工具函数
│   │   ├── db.py               # 数据库连接
│   │   ├── logger.py           # 操作日志工具
│   │   └── config.py           # 配置管理
│   ├── app.py                  # Flask应用入口
│   ├── config.py               # 全局配置
│   └── requirements.txt        # Python依赖
├── admin-frontend/             # 管理前端 (Vue3 + Element Plus)
│   ├── src/
│   │   ├── views/              # 页面组件
│   │   ├── router/             # 路由配置
│   │   ├── utils/              # 工具函数
│   │   └── api/                # API请求封装
│   ├── package.json
│   └── vite.config.js
├── user-frontend/              # 用户前端 (Vue3 + Naive UI) [待开发]
├── crawler/                    # Scrapy爬虫 [待开发]
└── README.md                   # 项目说明文档
```

---

## 📊 系统截图

### 仪表盘
![仪表盘截图][待补充]

### 数据管理
![数据管理截图][待补充]

### 任务管理
![任务管理截图][待补充]

### 标注工作台
![标注工作台截图][待补充]

### 审核管理
![审核管理截图][待补充]

### 操作日志
![操作日志截图][待补充]

---

## 📝 API接口说明

### 认证接口
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/register` | 用户注册 |
| GET | `/api/auth/me` | 获取当前用户信息 |
| GET | `/api/auth/users` | 获取用户列表（管理员） |

### 数据接口
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/data` | 获取数据列表 |
| POST | `/api/data` | 新增数据 |
| PUT | `/api/data/<id>` | 更新数据 |
| DELETE | `/api/data/<id>` | 删除数据 |
| DELETE | `/api/data/batch` | 批量删除 |
| GET | `/api/data/export` | 导出数据 |
| POST | `/api/data/import` | 导入数据 |

### 任务接口
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/tasks` | 获取任务列表 |
| POST | `/api/tasks` | 创建任务 |
| PUT | `/api/tasks/<id>` | 更新任务 |
| DELETE | `/api/tasks/<id>` | 删除任务 |
| POST | `/api/tasks/<id>/claim` | 领取任务 |

### 标注接口
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/annotations` | 提交标注 |
| PUT | `/api/annotations/<id>/review` | 审核标注 |
| GET | `/api/annotations/my` | 我的标注 |
| GET | `/api/annotations/consistency` | 一致性统计 |

### 日志接口
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/logs` | 获取操作日志（管理员） |
| GET | `/api/logs/actions` | 获取操作类型列表 |

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

**开发规范：**
- 代码风格：PEP8 (Python) / ESLint (Vue)
- 提交信息：`feat(module): description`
- 分支策略：main（稳定）/ develop（开发）/ feature/*（特性）

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 📞 联系方式

如有问题或建议，请提交 Issue 或发送邮件至开发团队。

---

*项目维护中，持续更新...* 🚀
