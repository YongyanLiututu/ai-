# AI Document Review Platform - Frontend

AI文档审理系统前端，基于React + TypeScript + Vite + TailwindCSS + shadcn/ui。

## 技术栈

- **React 18** - UI框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **TailwindCSS** - 样式框架
- **shadcn/ui** - UI组件库
- **Zustand** - 状态管理
- **React Query** - 数据获取和缓存
- **React Router v6** - 路由管理
- **React Hook Form + Zod** - 表单验证

## 项目结构

```
frontend/
├── src/
│   ├── api/              # API客户端和hooks
│   │   ├── client.ts     # fetch封装
│   │   ├── auth.ts       # 认证API
│   │   ├── user.ts       # 用户API
│   │   └── admin.ts      # 管理员API
│   ├── components/       # UI组件
│   │   └── ui/          # shadcn/ui组件
│   ├── hooks/           # 自定义hooks
│   ├── layouts/         # 布局组件
│   ├── pages/           # 页面组件
│   │   ├── login/       # 登录页
│   │   ├── user/        # 用户页面
│   │   └── admin/       # 管理员页面
│   ├── store/           # Zustand状态管理
│   ├── lib/             # 工具函数
│   ├── App.tsx          # 主应用组件
│   └── main.tsx         # 入口文件
├── package.json
├── vite.config.ts
└── tailwind.config.js
```

## 安装与运行

### 1. 安装依赖

```bash
cd frontend
npm install
# 或
yarn install
# 或
pnpm install
```

### 2. 配置环境变量

创建 `.env` 文件（可选）：

```env
VITE_API_BASE_URL=/api
```

### 3. 启动开发服务器

```bash
npm run dev
# 或
yarn dev
# 或
pnpm dev
```

访问 http://localhost:3000

### 4. 构建生产版本

```bash
npm run build
# 或
yarn build
# 或
pnpm build
```

## 功能页面

### 用户端

1. **登录页** (`/login`)
   - 邮箱密码登录
   - 表单验证
   - 自动跳转到对应角色页面

2. **上传文档** (`/user/upload`)
   - 支持PDF上传
   - 支持QA模板填写
   - 上传进度显示
   - 自动启动审理

3. **审理进度** (`/user/progress/:taskId`)
   - SSE实时进度推送
   - 阶段步骤可视化
   - 实时日志显示

4. **审理报告** (`/user/report/:docId`)
   - 风险等级展示
   - 风险项分类展示
   - 证据列表
   - 修改建议

5. **历史记录** (`/user/history`)
   - 表格展示历史记录
   - 按时间排序
   - 快速跳转到报告

### 管理员端

1. **知识库管理** (`/admin/kb`)
   - PDF上传
   - 知识库列表
   - 重建知识库索引

2. **规则管理** (`/admin/rules`)
   - 敏感关键词管理
   - 正则表达式管理
   - 增删改查操作

## API对接

前端通过以下方式与后端通信：

1. **REST API**: 使用React Query进行数据获取和缓存
2. **SSE**: 使用EventSource接收实时进度更新
3. **认证**: JWT Token存储在localStorage，自动添加到请求头

### API客户端配置

所有API请求通过 `src/api/client.ts` 统一处理：
- 自动添加Authorization header
- 401自动跳转登录
- 统一错误处理

## 状态管理

使用Zustand管理全局状态：

- `auth-store.ts`: 认证状态（用户信息、登录状态）

## 样式系统

- 使用TailwindCSS进行样式设计
- shadcn/ui组件库提供一致的UI风格
- 支持响应式设计
- 白底学术风格

## 开发说明

### 添加新页面

1. 在 `src/pages/` 创建页面组件
2. 在 `src/App.tsx` 添加路由
3. 如需API，在 `src/api/` 添加对应hooks

### 添加新组件

1. 基础UI组件放在 `src/components/ui/`
2. 业务组件放在 `src/components/`

### 表单验证

使用React Hook Form + Zod进行表单验证：

```tsx
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'

const schema = z.object({
  email: z.string().email(),
  password: z.string().min(6),
})

const { register, handleSubmit, formState: { errors } } = useForm({
  resolver: zodResolver(schema),
})
```

## 注意事项

1. **后端API**: 确保后端服务运行在 http://localhost:8000
2. **CORS**: 后端已配置CORS，支持跨域请求
3. **Token管理**: Token存储在localStorage，注意安全性
4. **SSE连接**: 进度页面使用SSE，需要后端支持

## License

MIT

