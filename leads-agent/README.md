# 🌐 Foreign Trade Agent — 外贸客户智能开发系统

> AI 驱动的全栈外贸获客工具：线索发现 → 公司背调 → 开发信生成 → 跟进管理，一站式完成。

![Version](https://img.shields.io/badge/version-1.0-blue)
![Frontend](https://img.shields.io/badge/frontend-React_18_+_TypeScript-61DAFB)
![Backend](https://img.shields.io/badge/backend-FastAPI_+_Python-009688)
![DB](https://img.shields.io/badge/database-SQLite-lightgrey)
![AI](https://img.shields.io/badge/AI-GPT--4o-412991)
![Status](https://img.shields.io/badge/build-passing-brightgreen)

---

## 🎯 解决什么问题

外贸从业者的三大痛点：

| 痛点 | 传统方式 | 本系统 |
|------|--------|--------|
| 🔍 找客户 | 手动翻海关数据/展会名录，数小时 | AI 智能搜索，分钟级产出 10+ 线索 |
| 📝 写开发信 | 逐封构思，耗时且质量不稳定 | 结合客户背调自动生成个性化英文开发信 |
| 📅 管跟进 | 散乱的备忘录/Excel，经常遗漏 | 结构化跟进看板，到期自动提醒 |

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| 🔍 **线索发现** | 按国家/行业/关键词搜索潜在采购商，支持 Google Search API |
| 🏢 **自动背调** | Playwright 爬取官网 → GPT-4o 结构化提取公司简介/产品/规模 |
| ✉️ **开发信生成** | 基于背调报告 + 用户产品信息 → 个性化英文开发信 |
| 👥 **客户管理** | 客户列表，状态标记（待联系 / 已发信 / 已回复 / 无效） |
| 📅 **跟进提醒** | APScheduler 定时任务，到期桌面/应用内通知 |
| ⚙️ **产品设置** | 录入自家产品信息，作为开发信生成的上下文 |

## 🖼️ 界面预览

```
┌──────────────────────────────────────────────────────────┐
│  [LOGO]  外贸客户 Agent            [🔔通知] [⚙️设置]    │
├──────────────┬───────────────────────────────────────────┤
│              │                                           │
│  🔍 线索发现  │  ┌─ 线索发现 ─────────────────────────┐  │
│  👥 我的客户  │  │  国家: [🇺🇸美国] 行业: [电子配件]    │  │
│  📅 跟进日历  │  │  关键词: [laptop sleeve] [🔍搜索]   │  │
│  ✉️ 开发信库  │  ├───────────────────────────────────┤  │
│  ⚙️ 产品设置  │  │  搜索结果 (共 24 条)               │  │
│              │  │  ┌ ABC Trading Co.  🇺🇸 笔记本配件  │  │
│              │  │  │ [背调] [开发信] [加入客户库]     │  │
│              │  │  └──────────────────────────────  │  │
│              │  │  ┌ TechBuy GmbH  🇩🇪 电子产品      │  │
│              │  │  │ [背调] [开发信] [加入客户库]     │  │
│              │  │  └──────────────────────────────  │  │
├──────────────┴───────────────────────────────────────────┤
```

## 🏗️ 系统架构

```
Frontend (Vite + React + MUI + Tailwind)
     │ HTTP REST
Backend (FastAPI + Python)
     │
     ├── Agent Service (编排：搜索→背调→开发信)
     │    ├── Search Service (Google Search API)
     │    ├── Scraping Service (Playwright 无头浏览器)
     │    └── LLM Service (GPT-4o API)
     │
     ├── CRM Service (客户 CRUD + 状态流转)
     │
     ├── Notification Service (APScheduler 定时提醒)
     │
     └── SQLite DB (6 张数据表)
```

## 📊 数据模型

| 表 | 用途 | 关键字段 |
|------|------|--------|
| `leads` | 线索/客户 | 公司名、网址、国家、行业、状态 |
| `companies` | 背调报告 | 公司简介、产品、规模、关键联系人、原始报告 |
| `email_drafts` | 开发信 | 主题、正文、语气、模板名 |
| `follow_ups` | 跟进记录 | 计划时间、备注、完成状态 |
| `notifications` | 通知 | 消息、已读状态 |
| `product_profiles` | 产品信息 | 公司名、产品、优势、目标市场 |

## 🚀 快速启动

### 环境要求
- Python 3.10+
- Node.js 18+
- OpenAI API Key
- Google Custom Search API Key（用于线索搜索）

### 后端启动
```bash
cd leads-agent/backend

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入 OPENAI_API_KEY 等

# 启动服务（端口 8000）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动
```bash
cd leads-agent/frontend

# 安装依赖
npm install

# 启动开发服务器（端口 5173）
npm run dev
```

访问：http://localhost:5173

### 首次使用流程
1. 打开「产品设置」→ 填写你的产品信息（如 UTOPAtouch S-touch）
2. 进入「线索发现」→ 输入目标市场条件搜索
3. 点击「背调」→ 自动爬取官网并生成结构化报告
4. 点击「生成开发信」→ AI 结合背调 + 产品信息生成个性化邮件

## 📁 项目结构

```
leads-agent/
├── docs/
│   ├── PRD.md              # 产品需求文档
│   ├── ARCHITECTURE.md     # 系统架构设计
│   └── DELIVERY.md         # 交付报告
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── config.py        # 配置管理
│   │   ├── database.py      # SQLite 连接
│   │   ├── models/          # 6 个 ORM 模型
│   │   ├── schemas/         # 6 个 Pydantic Schema
│   │   ├── routers/         # 7 个路由模块（24 个 API 端点）
│   │   ├── services/        # 6 个服务层
│   │   └── utils/           # Prompt 模板
│   ├── tests/               # 单元测试
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/           # 5 个页面组件
│   │   ├── components/      # 10 个 UI 组件
│   │   ├── stores/          # 4 个 Zustand Store
│   │   ├── api/             # 8 个 API 调用模块
│   │   ├── types/           # TypeScript 类型定义
│   │   └── utils/           # 工具函数
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── package.json
└── start.py                 # 一键启动脚本
```

## 📡 API 接口总览

基础路径：`/api/v1`，共 24 个端点

| 模块 | 示例端点 | 说明 |
|------|--------|------|
| 线索搜索 | `POST /leads/search` | 按条件搜索潜在客户 |
| 背调 | `POST /leads/{id}/investigate` | 触发背调爬虫 |
| 开发信 | `POST /leads/{id}/generate-email` | 生成个性化开发信 |
| 客户管理 | `GET /crm/customers` | 客户列表（分页+筛选） |
| 跟进 | `POST /leads/{id}/follow-ups` | 创建跟进提醒 |
| 通知 | `GET /notifications/unread-count` | 未读通知数 |
| 设置 | `GET /settings/product-profile` | 获取产品信息 |

完整 API 文档：启动后端后访问 http://localhost:8000/docs

## 🔧 技术亮点

- **全栈 TypeScript + Python**：前端 React 18 + TypeScript + MUI + Tailwind，后端 FastAPI + SQLAlchemy
- **Agent 编排模式**：搜索 → 爬虫 → LLM 三服务协同，状态持久化
- **Playwright 爬虫**：无头浏览器自动抓取目标公司官网关键信息
- **GPT-4o 集成**：结构化信息提取 + 个性化英文开发信生成
- **Zustand 状态管理**：前端 4 个独立 Store，数据流清晰
- **APScheduler 定时提醒**：跟进到期自动创建通知
- **SPA 单端口部署**：前端静态文件由 FastAPI 直接托管

## 👤 作者

**Jason** — 外贸从业者，用 AI 工具独立开发的全栈项目。

---

*Built with ❤️ and AI · React + FastAPI + GPT-4o*
