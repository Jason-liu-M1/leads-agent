# 外贸客户智能开发 Agent — 系统架构设计

> 项目代号：`foreign_trade_agent`  
> 技术栈：Vite + React + MUI + Tailwind CSS / Python FastAPI / SQLite / GPT-4o  
> 文档版本：v1.0  
> 最后更新：2026-05-27

---

## 1. 系统架构概览

```mermaid
graph TB
    subgraph Frontend["前端 (Vite + React + MUI + Tailwind)"]
        UI_Pages["页面组件"]
        UI_Stores["状态管理 (Zustand)"]
        UI_Services["API 调用层"]
    end

    subgraph Backend["后端 (Python FastAPI)"]
        API_Router["API 路由层"]
        Agent_Service["Agent 编排服务"]
        Search_Service["搜索服务"]
        Scraping_Service["背调爬虫服务 (Playwright)"]
        LLM_Service["LLM 服务 (GPT-4o)"]
        CRM_Service["客户管理服务"]
        Notify_Service["通知/提醒服务 (APScheduler)"]
    end

    subgraph Data["数据层"]
        SQLite[(SQLite DB)]
        FileStore["文件存储 (背调报告)"]
    end

    subgraph External["外部服务"]
        GoogleSearch["Google Search API"]
        GPT4o["OpenAI GPT-4o API"]
        TargetSite["目标公司官网"]
        LinkedIn["LinkedIn 公开页面"]
    end

    UI_Pages --> UI_Stores
    UI_Stores --> UI_Services
    UI_Services -->|HTTP REST| API_Router

    API_Router --> Agent_Service
    API_Router --> CRM_Service
    API_Router --> Notify_Service

    Agent_Service --> Search_Service
    Agent_Service --> Scraping_Service
    Agent_Service --> LLM_Service

    Search_Service -->|搜索请求| GoogleSearch
    Scraping_Service -->|页面爬取| TargetSite
    Scraping_Service -->|公开信息| LinkedIn
    LLM_Service -->|文本生成| GPT4o

    CRM_Service --> SQLite
    Notify_Service --> SQLite
    Agent_Service --> SQLite
    Scraping_Service --> FileStore

    SQLite -.->|APScheduler 定时触发| Notify_Service
```

---

## 2. 目录结构

```
leads-agent/
├── docs/
│   └── ARCHITECTURE.md
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI 入口，挂载路由、CORS、生命周期
│   │   ├── config.py                  # 配置管理（环境变量 / .env）
│   │   ├── database.py                # SQLite 连接、会话管理
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── lead.py                # 线索 ORM 模型
│   │   │   ├── company.py             # 公司背调 ORM 模型
│   │   │   ├── email_draft.py         # 开发信 ORM 模型
│   │   │   ├── follow_up.py           # 跟进记录 ORM 模型
│   │   │   ├── notification.py        # 通知 ORM 模型
│   │   │   └── product_profile.py     # 用户产品信息 ORM 模型
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── lead.py                # 线索 Pydantic Schema
│   │   │   ├── company.py             # 公司背调 Pydantic Schema
│   │   │   ├── email_draft.py         # 开发信 Pydantic Schema
│   │   │   ├── follow_up.py           # 跟进记录 Pydantic Schema
│   │   │   ├── notification.py        # 通知 Pydantic Schema
│   │   │   └── product_profile.py     # 用户产品信息 Pydantic Schema
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── leads.py               # 线索搜索 API
│   │   │   ├── companies.py           # 背调报告 API
│   │   │   ├── email_drafts.py        # 开发信 API
│   │   │   ├── crm.py                 # 客户管理 API
│   │   │   ├── follow_ups.py          # 跟进提醒 API
│   │   │   ├── notifications.py       # 通知 API
│   │   │   └── settings.py            # 产品设置 / 配置 API
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── search_service.py      # 搜索引擎封装
│   │   │   ├── scraping_service.py    # Playwright 爬虫封装
│   │   │   ├── llm_service.py         # GPT-4o 调用封装
│   │   │   ├── agent_service.py       # Agent 编排（搜索→背调→开发信）
│   │   │   ├── crm_service.py         # 客户 CRUD 逻辑
│   │   │   └── notification_service.py # APScheduler 通知逻辑
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── prompt_templates.py    # GPT Prompt 模板
│   ├── alembic/                       # 数据库迁移（可选）
│   ├── tests/
│   │   ├── test_search.py
│   │   ├── test_scraping.py
│   │   ├── test_llm.py
│   │   └── test_crm.py
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── frontend/
│   ├── public/
│   │   └── favicon.ico
│   ├── src/
│   │   ├── main.tsx                   # React 入口
│   │   ├── App.tsx                    # 根组件 + 路由挂载
│   │   ├── api/
│   │   │   ├── client.ts              # Axios 实例 + 拦截器
│   │   │   ├── leads.ts               # 线索搜索 API 调用
│   │   │   ├── companies.ts           # 背调 API 调用
│   │   │   ├── emailDrafts.ts         # 开发信 API 调用
│   │   │   ├── crm.ts                 # 客户管理 API 调用
│   │   │   ├── followUps.ts           # 跟进提醒 API 调用
│   │   │   ├── notifications.ts       # 通知 API 调用
│   │   │   └── settings.ts            # 设置 API 调用
│   │   ├── stores/
│   │   │   ├── leadStore.ts           # 线索状态
│   │   │   ├── crmStore.ts            # 客户管理状态
│   │   │   ├── notificationStore.ts   # 通知状态
│   │   │   └── settingsStore.ts       # 设置状态
│   │   ├── pages/
│   │   │   ├── LeadDiscovery.tsx       # 线索发现页
│   │   │   ├── CompanyReport.tsx       # 客户背调报告页
│   │   │   ├── EmailDraftPage.tsx      # 开发信生成页
│   │   │   ├── CustomerDetail.tsx      # 客户详情 + 跟进管理页
│   │   │   └── ProductSettings.tsx     # 产品设置页
│   │   ├── components/
│   │   │   ├── Layout.tsx             # 全局布局（侧边栏 + 顶栏）
│   │   │   ├── LeadCard.tsx           # 线索卡片组件
│   │   │   ├── LeadSearchForm.tsx     # 搜索表单组件
│   │   │   ├── CompanyInfoPanel.tsx   # 背调信息面板
│   │   │   ├── EmailEditor.tsx        # 开发信编辑器组件
│   │   │   ├── CustomerTable.tsx      # 客户列表表格
│   │   │   ├── FollowUpTimeline.tsx   # 跟进时间线组件
│   │   │   ├── NotificationBell.tsx   # 通知铃铛组件
│   │   │   ├── StatusBadge.tsx        # 客户状态标签
│   │   │   └── ProductProfileForm.tsx  # 产品信息表单
│   │   ├── types/
│   │   │   └── index.ts               # TypeScript 类型定义
│   │   └── utils/
│   │       ├── constants.ts           # 常量定义
│   │       └── formatters.ts          # 格式化工具
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── package.json
└── .gitignore
```

---

## 3. 数据模型

### 3.1 ER 关系图

```mermaid
erDiagram
    LEAD ||--o| COMPANY : "has"
    LEAD ||--o| EMAIL_DRAFT : "has"
    LEAD ||--o{ FOLLOW_UP : "has"
    LEAD ||--o{ NOTIFICATION : "triggers"
    PRODUCT_PROFILE ||--o{ EMAIL_DRAFT : "used_in"

    LEAD {
        int id PK
        string company_name
        string website
        string country
        string industry
        string source_url
        string linkedin_url
        string status
        datetime created_at
        datetime updated_at
    }

    COMPANY {
        int id PK
        int lead_id FK
        string overview
        string products
        string scale
        string headquarters
        string founded_year
        string key_contacts
        text raw_report
        datetime scraped_at
    }

    EMAIL_DRAFT {
        int id PK
        int lead_id FK
        int product_profile_id FK
        string subject
        text body
        string tone
        string template_name
        datetime created_at
    }

    FOLLOW_UP {
        int id PK
        int lead_id FK
        datetime scheduled_at
        string note
        boolean is_completed
        datetime completed_at
        datetime created_at
    }

    NOTIFICATION {
        int id PK
        int lead_id FK
        int follow_up_id FK
        string message
        boolean is_read
        datetime created_at
    }

    PRODUCT_PROFILE {
        int id PK
        string company_name
        text description
        string main_products
        string advantages
        string target_markets
        boolean is_default
        datetime created_at
        datetime updated_at
    }
```

### 3.2 表结构详细定义

#### `leads` — 线索/客户表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `company_name` | VARCHAR(255) | NOT NULL | 公司名称 |
| `website` | VARCHAR(500) | | 公司官网 |
| `country` | VARCHAR(100) | | 国家/地区 |
| `industry` | VARCHAR(200) | | 行业 |
| `source_url` | VARCHAR(500) | | 搜索来源 URL |
| `linkedin_url` | VARCHAR(500) | | LinkedIn 页面 URL |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 状态：pending/contacted/replied/invalid |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |
| `updated_at` | DATETIME | NOT NULL, DEFAULT NOW | 更新时间 |

#### `companies` — 公司背调报告表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `lead_id` | INTEGER | FK → leads.id, UNIQUE | 关联线索 |
| `overview` | TEXT | | 公司简介 |
| `products` | TEXT | | 产品方向/主营产品 |
| `scale` | VARCHAR(100) | | 规模（人数/营收） |
| `headquarters` | VARCHAR(200) | | 总部地址 |
| `founded_year` | VARCHAR(20) | | 成立年份 |
| `key_contacts` | TEXT | | 关键联系人（JSON） |
| `raw_report` | TEXT | | 爬取原始内容（Markdown） |
| `scraped_at` | DATETIME | | 爬取时间 |

#### `email_drafts` — 开发信表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `lead_id` | INTEGER | FK → leads.id | 关联线索 |
| `product_profile_id` | INTEGER | FK → product_profiles.id | 关联产品信息 |
| `subject` | VARCHAR(500) | | 邮件主题 |
| `body` | TEXT | NOT NULL | 邮件正文 |
| `tone` | VARCHAR(20) | DEFAULT 'professional' | 语气：professional/casual/formal |
| `template_name` | VARCHAR(100) | | 使用的模板名称 |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |

#### `follow_ups` — 跟进记录表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `lead_id` | INTEGER | FK → leads.id | 关联线索 |
| `scheduled_at` | DATETIME | NOT NULL | 计划跟进时间 |
| `note` | TEXT | | 跟进备注 |
| `is_completed` | BOOLEAN | DEFAULT FALSE | 是否已完成 |
| `completed_at` | DATETIME | | 实际完成时间 |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |

#### `notifications` — 通知表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `lead_id` | INTEGER | FK → leads.id | 关联线索 |
| `follow_up_id` | INTEGER | FK → follow_ups.id | 关联跟进 |
| `message` | TEXT | NOT NULL | 通知内容 |
| `is_read` | BOOLEAN | DEFAULT FALSE | 是否已读 |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |

#### `product_profiles` — 用户产品信息表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| `id` | INTEGER | PK, AUTOINCREMENT | 主键 |
| `company_name` | VARCHAR(255) | NOT NULL | 我方公司名 |
| `description` | TEXT | | 公司描述 |
| `main_products` | TEXT | | 主营产品 |
| `advantages` | TEXT | | 核心优势 |
| `target_markets` | TEXT | | 目标市场 |
| `is_default` | BOOLEAN | DEFAULT FALSE | 是否为默认配置 |
| `created_at` | DATETIME | NOT NULL, DEFAULT NOW | 创建时间 |
| `updated_at` | DATETIME | NOT NULL, DEFAULT NOW | 更新时间 |

---

## 4. API 接口设计

### 4.1 接口总览

基础路径：`/api/v1`

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| **线索搜索** | POST | `/leads/search` | 按条件搜索潜在客户 |
| **线索搜索** | GET | `/leads` | 获取线索列表（分页+筛选） |
| **线索搜索** | GET | `/leads/{id}` | 获取线索详情 |
| **线索搜索** | PATCH | `/leads/{id}` | 更新线索（改状态等） |
| **线索搜索** | DELETE | `/leads/{id}` | 删除线索 |
| **背调** | POST | `/leads/{id}/investigate` | 触发背调爬虫 |
| **背调** | GET | `/leads/{id}/company` | 获取背调报告 |
| **背调** | GET | `/companies/{id}/export` | 导出背调报告（Markdown） |
| **开发信** | POST | `/leads/{id}/generate-email` | 生成开发信 |
| **开发信** | GET | `/leads/{id}/email-drafts` | 获取线索的开发信列表 |
| **开发信** | GET | `/email-drafts/{id}` | 获取开发信详情 |
| **开发信** | PUT | `/email-drafts/{id}` | 更新开发信内容 |
| **开发信** | DELETE | `/email-drafts/{id}` | 删除开发信 |
| **客户管理** | GET | `/crm/customers` | 客户列表（支持状态筛选） |
| **客户管理** | PATCH | `/crm/customers/{id}/status` | 更新客户状态 |
| **跟进** | POST | `/leads/{id}/follow-ups` | 创建跟进提醒 |
| **跟进** | GET | `/leads/{id}/follow-ups` | 获取跟进历史 |
| **跟进** | PATCH | `/follow-ups/{id}` | 更新跟进（标记完成） |
| **跟进** | DELETE | `/follow-ups/{id}` | 删除跟进 |
| **通知** | GET | `/notifications` | 获取通知列表 |
| **通知** | PATCH | `/notifications/{id}/read` | 标记通知已读 |
| **通知** | GET | `/notifications/unread-count` | 未读通知数 |
| **设置** | GET | `/settings/product-profile` | 获取产品信息 |
| **设置** | POST | `/settings/product-profile` | 创建产品信息 |
| **设置** | PUT | `/settings/product-profile/{id}` | 更新产品信息 |
| **设置** | DELETE | `/settings/product-profile/{id}` | 删除产品信息 |

### 4.2 核心接口详细定义

#### POST `/api/v1/leads/search`

搜索潜在客户线索。

**请求体**：
```json
{
  "keywords": "LED lighting manufacturer",
  "country": "Germany",
  "industry": "Lighting",
  "max_results": 20
}
```

**响应体**：
```json
{
  "code": 0,
  "data": {
    "leads": [
      {
        "id": 1,
        "company_name": "LumiTech GmbH",
        "website": "https://lumitech.de",
        "country": "Germany",
        "industry": "Lighting",
        "source_url": "https://google.com/search?q=...",
        "linkedin_url": null,
        "status": "pending",
        "created_at": "2026-05-27T10:00:00Z",
        "updated_at": "2026-05-27T10:00:00Z"
      }
    ],
    "total": 15
  },
  "message": "success"
}
```

#### POST `/api/v1/leads/{id}/investigate`

触发背调爬虫，爬取目标公司官网并生成结构化报告。

**请求体**：
```json
{
  "include_linkedin": false
}
```

**响应体**：
```json
{
  "code": 0,
  "data": {
    "company_id": 1,
    "lead_id": 1,
    "overview": "LumiTech is a German LED lighting manufacturer...",
    "products": "LED panels, industrial lighting, smart lighting systems",
    "scale": "50-200 employees",
    "headquarters": "Munich, Germany",
    "founded_year": "2012",
    "key_contacts": [
      {"name": "Thomas Mueller", "title": "CEO"}
    ],
    "raw_report": "# LumiTech GmbH\n## Overview\n...",
    "scraped_at": "2026-05-27T10:05:00Z"
  },
  "message": "success"
}
```

#### POST `/api/v1/leads/{id}/generate-email`

基于背调报告 + 用户产品信息生成开发信。

**请求体**：
```json
{
  "product_profile_id": 1,
  "tone": "professional",
  "template_name": null,
  "custom_instructions": "Emphasize our price advantage"
}
```

**响应体**：
```json
{
  "code": 0,
  "data": {
    "id": 1,
    "lead_id": 1,
    "subject": "Partnership Opportunity: High-Quality LED Components for LumiTech",
    "body": "Dear Thomas,\n\nI came across LumiTech GmbH...",
    "tone": "professional",
    "template_name": null,
    "created_at": "2026-05-27T10:10:00Z"
  },
  "message": "success"
}
```

#### GET `/api/v1/crm/customers`

客户列表，支持状态筛选与分页。

**查询参数**：
| 参数 | 类型 | 说明 |
|------|------|------|
| `status` | string | 筛选状态：pending/contacted/replied/invalid |
| `page` | int | 页码，默认 1 |
| `page_size` | int | 每页条数，默认 20 |
| `keyword` | string | 公司名称搜索 |

**响应体**：
```json
{
  "code": 0,
  "data": {
    "customers": [...],
    "total": 100,
    "page": 1,
    "page_size": 20
  },
  "message": "success"
}
```

---

## 5. 核心模块说明

| 模块 | 职责 |
|------|------|
| **Agent 编排服务** (`agent_service.py`) | 编排完整的 Agent 工作流：搜索 → 背调 → 开发信生成。协调搜索、爬虫、LLM 三个子服务，管理中间状态持久化。 |
| **搜索服务** (`search_service.py`) | 封装搜索引擎 API 调用。当前实现 Google Search 公开接口，预留 SerpAPI/Bing Search 接口适配。返回结构化线索列表。 |
| **背调爬虫服务** (`scraping_service.py`) | 使用 Playwright 无头浏览器爬取目标公司官网，提取公司简介/产品方向/规模等信息。支持 LinkedIn 公开页面降级处理。输出结构化 JSON + Markdown 原文。 |
| **LLM 服务** (`llm_service.py`) | 封装 OpenAI GPT-4o API 调用。提供背调信息结构化提取、开发信生成两个核心 Prompt。支持 Tone/Template 参数化。 |
| **客户管理服务** (`crm_service.py`) | 客户 CRUD、状态流转（pending → contacted → replied / invalid）、客户列表筛选与分页。 |
| **通知/提醒服务** (`notification_service.py`) | 基于 APScheduler 实现定时任务。跟进到期时创建应用内通知。提供通知列表查询、已读标记、未读计数。 |
| **配置管理** (`config.py`) | 集中管理环境变量：OPENAI_API_KEY、SEARCH_API_KEY、DATABASE_URL 等。使用 pydantic-settings。 |
| **数据库层** (`database.py`) | SQLite 连接管理、SQLAlchemy 会话工厂、表自动创建。 |

---

## 6. Agent 工作流程

### 6.1 完整链路时序图

```mermaid
sequenceDiagram
    actor User
    participant FE as 前端
    participant API as FastAPI
    participant Agent as Agent编排
    participant Search as 搜索服务
    participant Scraper as 爬虫服务
    participant LLM as LLM服务
    participant DB as SQLite

    User->>FE: 输入搜索条件（国家/行业/关键词）
    FE->>API: POST /leads/search
    API->>Agent: search_leads(params)
    Agent->>Search: google_search(keywords, country)
    Search-->>Agent: 搜索结果列表
    Agent->>DB: 批量写入 leads 表
    Agent-->>API: 返回线索列表
    API-->>FE: 展示线索卡片

    User->>FE: 点击"背调"按钮
    FE->>API: POST /leads/{id}/investigate
    API->>Agent: investigate_lead(lead_id)
    Agent->>Scraper: scrape_website(lead.website)
    Scraper->>Scraper: Playwright 爬取官网
    Scraper-->>Agent: 页面原始内容
    Agent->>LLM: extract_company_info(raw_content)
    LLM-->>Agent: 结构化公司信息
    Agent->>DB: 写入 companies 表
    Agent-->>API: 返回背调报告
    API-->>FE: 展示背调报告

    User->>FE: 点击"生成开发信"
    FE->>API: POST /leads/{id}/generate-email
    API->>Agent: generate_email(lead_id, profile_id, tone)
    Agent->>DB: 读取 company + product_profile
    Agent->>LLM: generate_cold_email(company_info, product_info, tone)
    LLM-->>Agent: 开发信内容（subject + body）
    Agent->>DB: 写入 email_drafts 表
    Agent-->>API: 返回开发信
    API-->>FE: 展示开发信编辑器

    User->>FE: 编辑并确认开发信，标记客户为"已发信"
    FE->>API: PATCH /leads/{id} {status: "contacted"}
    FE->>API: PUT /email-drafts/{id} {body: edited_body}

    User->>FE: 设置跟进提醒
    FE->>API: POST /leads/{id}/follow-ups {scheduled_at, note}
    API->>DB: 写入 follow_ups 表
    API->>Agent: schedule_reminder(follow_up_id, scheduled_at)
    Agent-->>API: 调度确认

    Note over Agent,DB: APScheduler 到期触发
    Agent->>DB: 创建 notification 记录
    Agent-->>FE: SSE/轮询 通知推送
```

### 6.2 客户状态流转

```mermaid
stateDiagram-v2
    [*] --> pending : 搜索创建
    pending --> contacted : 发送开发信
    contacted --> replied : 收到回复
    contacted --> pending : 重新联系
    replied --> contacted : 继续跟进
    pending --> invalid : 标记无效
    contacted --> invalid : 标记无效
    replied --> invalid : 标记无效
    invalid --> pending : 恢复
```

---

## 7. 依赖包列表

### 7.1 后端 `requirements.txt`

```
fastapi==0.115.0
uvicorn[standard]==0.32.0
sqlalchemy==2.0.36
pydantic==2.9.0
pydantic-settings==2.5.0
httpx==0.27.0
openai==1.51.0
playwright==1.48.0
apscheduler==3.10.4
python-dotenv==1.0.1
beautifulsoup4==4.12.3
```

### 7.2 前端 `package.json` 关键依赖

```json
{
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.27.0",
    "@mui/material": "^6.1.0",
    "@mui/icons-material": "^6.1.0",
    "@emotion/react": "^11.13.0",
    "@emotion/styled": "^11.13.0",
    "axios": "^1.7.0",
    "zustand": "^5.0.0",
    "dayjs": "^1.11.13",
    "react-markdown": "^9.0.1"
  },
  "devDependencies": {
    "vite": "^5.4.0",
    "typescript": "^5.6.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.47",
    "autoprefixer": "^10.4.20",
    "@vitejs/plugin-react": "^4.3.0"
  }
}
```

---

## 8. 实现任务列表

### T01: 项目基础设施搭建

**内容**：初始化前后端项目结构、配置文件、入口文件、依赖声明。  
**源文件**：
- `backend/app/__init__.py`, `backend/app/main.py`, `backend/app/config.py`, `backend/app/database.py`
- `backend/requirements.txt`, `backend/.env.example`
- `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/index.html`
- `frontend/src/main.tsx`, `frontend/src/App.tsx`
- `.gitignore`

**依赖**：无  
**优先级**：P0

---

### T02: 数据层 — 模型 + Schema + 数据库初始化

**内容**：定义所有 SQLAlchemy ORM 模型、Pydantic Schema、数据库自动建表逻辑。  
**源文件**：
- `backend/app/models/lead.py`, `backend/app/models/company.py`, `backend/app/models/email_draft.py`, `backend/app/models/follow_up.py`, `backend/app/models/notification.py`, `backend/app/models/product_profile.py`, `backend/app/models/__init__.py`
- `backend/app/schemas/lead.py`, `backend/app/schemas/company.py`, `backend/app/schemas/email_draft.py`, `backend/app/schemas/follow_up.py`, `backend/app/schemas/notification.py`, `backend/app/schemas/product_profile.py`, `backend/app/schemas/__init__.py`

**依赖**：T01  
**优先级**：P0

---

### T03: 后端核心服务 + API 路由

**内容**：实现所有 Service 层业务逻辑（搜索、爬虫、LLM、Agent 编排、CRM、通知）和所有 FastAPI 路由端点。包含 Prompt 模板。  
**源文件**：
- `backend/app/services/search_service.py`, `backend/app/services/scraping_service.py`, `backend/app/services/llm_service.py`, `backend/app/services/agent_service.py`, `backend/app/services/crm_service.py`, `backend/app/services/notification_service.py`, `backend/app/services/__init__.py`
- `backend/app/routers/leads.py`, `backend/app/routers/companies.py`, `backend/app/routers/email_drafts.py`, `backend/app/routers/crm.py`, `backend/app/routers/follow_ups.py`, `backend/app/routers/notifications.py`, `backend/app/routers/settings.py`, `backend/app/routers/__init__.py`
- `backend/app/utils/prompt_templates.py`

**依赖**：T02  
**优先级**：P0

---

### T04: 前端页面 + 组件 + 状态管理

**内容**：实现所有页面组件、UI 组件、Zustand Store、API 调用层、类型定义。  
**源文件**：
- `frontend/src/pages/LeadDiscovery.tsx`, `frontend/src/pages/CompanyReport.tsx`, `frontend/src/pages/EmailDraftPage.tsx`, `frontend/src/pages/CustomerDetail.tsx`, `frontend/src/pages/ProductSettings.tsx`
- `frontend/src/components/Layout.tsx`, `frontend/src/components/LeadCard.tsx`, `frontend/src/components/LeadSearchForm.tsx`, `frontend/src/components/CompanyInfoPanel.tsx`, `frontend/src/components/EmailEditor.tsx`, `frontend/src/components/CustomerTable.tsx`, `frontend/src/components/FollowUpTimeline.tsx`, `frontend/src/components/NotificationBell.tsx`, `frontend/src/components/StatusBadge.tsx`, `frontend/src/components/ProductProfileForm.tsx`
- `frontend/src/stores/leadStore.ts`, `frontend/src/stores/crmStore.ts`, `frontend/src/stores/notificationStore.ts`, `frontend/src/stores/settingsStore.ts`
- `frontend/src/api/client.ts`, `frontend/src/api/leads.ts`, `frontend/src/api/companies.ts`, `frontend/src/api/emailDrafts.ts`, `frontend/src/api/crm.ts`, `frontend/src/api/followUps.ts`, `frontend/src/api/notifications.ts`, `frontend/src/api/settings.ts`
- `frontend/src/types/index.ts`, `frontend/src/utils/constants.ts`, `frontend/src/utils/formatters.ts`

**依赖**：T01  
**优先级**：P0

---

### T05: 集成联调 + 全流程打通

**内容**：前后端联调、Agent 完整工作流测试（搜索→背调→开发信）、通知推送测试、Bug 修复、全局样式微调。  
**源文件**：
- `frontend/src/App.tsx`（路由完善）
- `backend/app/main.py`（CORS/生命周期微调）
- `backend/tests/`（集成测试）
- 各模块 Bug 修复涉及的文件

**依赖**：T03, T04  
**优先级**：P0

---

### 任务依赖图

```mermaid
graph LR
    T01[T01: 项目基础设施] --> T02[T02: 数据层]
    T01 --> T04[T04: 前端页面+组件]
    T02 --> T03[T03: 后端服务+API]
    T03 --> T05[T05: 集成联调]
    T04 --> T05
```

---

## 9. 共享约定

### 9.1 API 通用规范

| 约定项 | 规范 |
|--------|------|
| **基础路径** | `/api/v1` |
| **响应格式** | `{ "code": 0, "data": {...}, "message": "success" }` |
| **错误响应** | `{ "code": <非0错误码>, "data": null, "message": "错误描述" }` |
| **分页参数** | `page`（从1开始）、`page_size`（默认20，最大100） |
| **分页响应** | `{ "items": [...], "total": 100, "page": 1, "page_size": 20 }` |
| **时间格式** | ISO 8601 UTC，如 `2026-05-27T10:00:00Z` |
| **ID 类型** | 整数，自增 |
| **CORS** | 后端允许 `http://localhost:5173`（Vite 默认端口） |

### 9.2 错误码规范

| 错误码 | 含义 |
|--------|------|
| `0` | 成功 |
| `1001` | 参数校验失败 |
| `1002` | 资源不存在 |
| `2001` | 搜索服务异常 |
| `2002` | 爬虫服务异常 |
| `2003` | LLM 服务异常（API Key 无效/额度不足） |
| `3001` | 数据库操作失败 |

### 9.3 前端约定

| 约定项 | 规范 |
|--------|------|
| **API 调用** | 统一通过 `src/api/client.ts` Axios 实例，自动附加 base URL |
| **状态管理** | Zustand，每个模块一个 Store |
| **路由** | React Router v6，懒加载页面组件 |
| **UI 框架** | MUI 组件为主，Tailwind 辅助布局与间距 |
| **通知轮询** | 前端每 30 秒轮询 `/notifications/unread-count` |

### 9.4 后端约定

| 约定项 | 规范 |
|--------|------|
| **数据库** | SQLAlchemy ORM + SQLite，同步模式 |
| **Schema** | Pydantic v2，区分 `Create` / `Update` / `Response` Schema |
| **依赖注入** | FastAPI `Depends` 注入 DB Session |
| **配置** | `pydantic-settings` + `.env` 文件 |
| **日志** | Python `logging` 模块，DEBUG 级别输出到控制台 |
| **Playwright** | 首次运行需 `playwright install chromium` |

### 9.5 环境变量

```env
# .env
OPENAI_API_KEY=sk-...
GOOGLE_SEARCH_API_KEY=...
GOOGLE_SEARCH_CX=...
DATABASE_URL=sqlite:///./foreign_trade_agent.db
APP_HOST=0.0.0.0
APP_PORT=8000
```

---

## 10. UNCLEAR / 假设说明

| 项 | 说明 |
|------|------|
| Google Search API | MVP 使用 Google Custom Search JSON API（需 API Key + CX），假设用户可自行申请；后续可替换为 SerpAPI |
| LinkedIn 爬取 | 假设仅爬取公开页面，不登录；如遇反爬则降级为手动填写 LinkedIn URL |
| 开发信发送 | MVP 不实现邮件发送功能，仅生成内容供用户复制到邮件客户端 |
| 多用户 | MVP 为单用户本地应用，不考虑用户认证与权限 |
| SSE/WebSocket | 通知推送 MVP 采用轮询方案，预留 SSE 升级接口 |
| 数据库迁移 | MVP 使用 SQLAlchemy `create_all` 自动建表，暂不引入 Alembic |
