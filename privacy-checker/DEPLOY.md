# 隐私合规检测工具 — 代理服务器部署指南

URL 抓取模式需要一个 CORS 代理服务器。以下是两种免费方案，**推荐方案 A**（更简单）。

---

## 方案 A：Vercel 部署（推荐，无需绑卡）

| 特性 | 说明 |
|------|------|
| 费用 | **完全免费**（Hobby 计划） |
| 绑卡 | **不需要** |
| 注册 | 邮箱或 GitHub 即可 |
| 免费额度 | 每月 100GB 流量，100 小时执行时间 |
| 国内访问 | 可用（偶尔稍慢） |

### 部署步骤

#### 第 1 步：注册 Vercel
1. 打开 https://vercel.com/signup
2. 用 **GitHub** 或 **邮箱** 注册登录

#### 第 2 步：创建项目
1. 登录后，点击 **"Add New"** → **"Project"**
2. 选择 **"Import Git Repository"**，导入 `vercel-proxy` 目录
   - 如果没有 Git 仓库，先点 **"Continue to Dashboard"**，然后选择其他方式
3. 或者更简单：直接点击 **"Create Empty Project"**，然后上传文件

#### 第 3 步（最简单的方式）：用 GitHub 部署
1. 在 GitHub 上创建一个新仓库（公开或私有都行）
2. 把 `vercel-proxy` 目录下的 **3 个文件** 上传到仓库根目录：
   - `api/proxy.js`
   - `vercel.json`
   - `package.json`
3. 回到 Vercel → **Add New → Project** → 选择刚创建的仓库 → **Deploy**

#### 第 4 步：获取地址
部署成功后，你会得到一个地址，类似：
```
https://privacy-checker-proxy-xxx.vercel.app
```

#### 第 5 步：在工具中配置
1. 打开 `index.html`
2. 点右上角 **⚙ 设置代理**
3. 填入：`https://privacy-checker-proxy-xxx.vercel.app/api/proxy`
4. 点 **测试连接** → ✅ 成功后点 **保存**

> ⚠️ 注意：Vercel 地址要带上 `/api/proxy` 后缀！

### 快速测试
在浏览器地址栏访问：
```
https://你的项目.vercel.app/api/proxy?url=https://www.baidu.com
```
如果能看到百度页面的 HTML，说明代理工作正常。

---

## 方案 B：Cloudflare Workers 部署

| 特性 | 说明 |
|------|------|
| 费用 | 完全免费 |
| 绑卡 | **需要绑定信用卡**（验证用，不扣费） |
| 免费额度 | 每天 10 万次请求 |
| 国内访问 | 高速可用 |

### 部署步骤

#### 第 1 步：注册 + 绑卡
1. 打开 https://dash.cloudflare.com/sign-up 注册
2. 点右上角头像 → **"我的个人资料"** → **"付款方式"** → 添加信用卡（不扣费）

#### 第 2 步：创建 Worker
1. 左侧边栏 → **"Workers 和 Pages"**
2. 确保顶部选的是 **"Workers"** 标签（不是 Pages）
3. 点右上方 **"创建"** → **"创建 Worker"**
4. 起个名字（如 `privacy-proxy`），点 **"部署"**
5. 点 **"编辑代码"**，清空默认代码，粘贴 `worker.js` 的全部内容
6. 点 **"保存并部署"**

#### 第 3 步：获取地址
```
https://privacy-proxy.你的子域.workers.dev
```

#### 第 4 步：在工具中配置
1. 打开 `index.html`
2. 点右上角 **⚙ 设置代理**
3. 填入 Worker 地址（不需要额外后缀）
4. 点 **测试连接** → ✅ 成功后点 **保存**

### 快速测试
```
https://你的worker名.workers.dev/?url=https://www.baidu.com
```

---

## 文件对照表

| 平台 | 代码文件 | 填入工具的地址格式 |
|------|---------|-------------------|
| **Vercel** | `vercel-proxy/api/proxy.js` | `https://xxx.vercel.app/api/proxy` |
| **Cloudflare** | `worker.js` | `https://xxx.workers.dev` |

两种方案工具都能自动识别，按对应格式填入即可。
