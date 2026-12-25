# 个人博客骨架（Hexo + 静态托管）

无服务器、纯静态的个人博客。用 Markdown 写作，构建后产出 `public/` 静态文件，可直接部署到任意静态托管平台。

## 本地使用

```bash
npm install          # 首次安装依赖
npm run start        # 本地预览 http://localhost:4000
npm run build        # 生成静态站点到 public/
npm run new -- "文章标题"   # 新建文章
```

新建的文章位于 `source/_posts/`，编辑后运行 `npm run start` 或 `npm run build` 即可看到效果。

## 目录结构

```
├── _config.yml                    # 站点配置（标题、作者、URL、主题、部署等）
├── _config.butterfly.yml          # Butterfly 主题覆盖配置（菜单、页脚、评论等）
├── source/
│   ├── _posts/                    # Markdown 文章
│   └── about/index.md             # 关于页
├── themes/minimal/                # 早期自定义主题（已停用，保留备用）
├── .github/workflows/deploy.yml   # GitHub Actions 自动部署
└── public/                        # 构建产物（部署这个目录，已被 .gitignore 忽略）
```

## 部署方式（任选其一）

### 方案 A：GitHub Pages 用户站点（当前配置，免费）

本仓库对应 GitHub 用户站点 `wxpt2.github.io`，`_config.yml` 中 `url` 已设为 `https://wxpt2.github.io`，`root` 为 `/`。

1. 在 GitHub 创建**公开**仓库，名称必须为 `wxpt2.github.io`（账号 `wxpt2` 的用户站点，不要勾选初始化 README）。
2. 仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。
3. 本地推送：
   ```bash
   git remote add origin https://github.com/wxpt2/wxpt2.github.io.git
   git push -u origin main
   ```
4. 推送后 `.github/workflows/deploy.yml` 自动执行 `npm ci && npm run build`，将 `public/` 发布到 GitHub Pages。约 1–2 分钟后访问 `https://wxpt2.github.io/`。

若改用自定义域名，把 `_config.yml` 的 `url` 换成你的域名，并在仓库根目录添加 `source/CNAME` 文件（内容为域名）。

**受限网络下的 API 同步**：若本机无法直连 `github.com` 的 Git 传输，可用随附脚本通过 GitHub REST API 提交（需 `repo`、`workflow` 权限的 PAT）：

```bash
export GITHUB_TOKEN=ghp_xxx
python scripts/sync_to_github.py "提交说明"
```

脚本会把所有 Git 跟踪的文件作为一次提交推送到 `main`，自动触发 Pages 重新构建。

### 方案 B：Cloudflare Pages（国内访问较快，免费额度大）

1. 登录 Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git。
2. 选择仓库，构建命令填 `npm run build`，输出目录填 `public`。
3. 环境变量设置 `NODE_VERSION=22`。
4. 可在自定义域名处绑定自己的域名。

### 方案 C：国内对象存储 + CDN（国内速度最优）

执行 `npm run build` 后，把 `public/` 目录同步到腾讯云 COS / 阿里云 OSS 并开启静态网站托管与 CDN 即可。

## 可选功能（同样无需服务器）

- **评论**：在 `_config.butterfly.yml` 中将 `comments.use` 设为 `Giscus`，并按 [giscus.app](https://giscus.app) 生成仓库与分类 ID 填入对应配置。
- **站内搜索**：在 `_config.butterfly.yml` 中将 `search.use` 设为 `local_search`，并安装 `hexo-generator-searchdb`。
- **访问统计**：Plausible / Umami / 百度统计，插入统计脚本即可。
