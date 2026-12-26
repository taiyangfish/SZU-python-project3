# 个人博客（Project 3 · Django）

一个符合项目三要求的 Django 个人博客：访客免登录可读全部文章，登录用户可发布文章并仅能编辑自己的文章。

## 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 生成数据库表
python manage.py migrate

# 3.（可选，最快体验）创建演示账号 Dawn / mina / kai 与 6 篇示例文章
python manage.py seed_posts

#    或者按作业要求手动创建超级用户，再到 /admin/ 添加两篇短文：
# python manage.py createsuperuser

# 4. 启动本地服务器
python manage.py runserver
```

浏览器打开：<http://127.0.0.1:8000/>
管理后台：<http://127.0.0.1:8000/admin/>

> **VS Code 小提示**
> 1. 不要在资源管理器里右键运行 `forms.py` / `models.py` 等单个文件，Django 必须由 `manage.py` 启动（本项目已让 `manage.py` 无参数时默认执行 `runserver`，所以右键运行 `manage.py` 也能起服务）。
> 2. 也可以在终端输入 `python manage.py runserver`，或按 **F5** / `Ctrl+Shift+B` 运行任务「启动博客网站 (runserver)」。
> 3. 终端出现 `Starting development server at http://127.0.0.1:8000/` 即启动成功。
> 4. 本机 PATH 中的 `python`（Python 3.14，已装 Django）即可直接运行，无需虚拟环境；`.vscode/settings.json` 只固定了解释器路径并设置 `"python.useEnvironmentsExtension": false`（跳过容易被 360 等杀软拦截的环境探测工具 `pet.exe`）和关闭终端自动激活脚本（避免终端卡住）。
> 5. 不想用 VS Code 时，可直接双击项目根目录的 **`启动博客.bat`** 启动服务并打开浏览器。

演示账号（运行 `seed_posts` 后可用）：`Dawn`（超级用户，所有示例文章作者）/ `mina`、`kai`（普通用户），密码均为 `blog123456`。

## 作业要求对应关系

| 作业要求 | 实现位置 |
|---|---|
| 首页自我介绍 + 按日期列出所有文章 + 全文可读 | `blogs/views.py: home`、`templates/blogs/home.html`、`post_detail.html` |
| 先有两篇文章（admin 添加） | `blogs/admin.py` + `BlogPost` 模型；`seed_posts` 可一键生成 |
| `BlogPost` 含 title / text / date_added / owner | `blogs/models.py` |
| 新建与编辑两个独立表单，保存后仍存在 | `blogs/views.py: new_post`、`edit_post`；`blogs/forms.py: NewPostForm` / `EditPostForm` |
| 新建时 owner = 当前登录用户 | `new_post()` 中 `post.owner = request.user` |
| 访客只读、登录才可写、只能改自己的文章 | `edit_post()` 在处理表单前检查 `post.owner != request.user`，返回 403 |
| 提交 GitHub 仓库 + 报告证据 | 见下方演示路径 |

## 权限演示路径（用于报告截图）

1. **未登录浏览器**：打开首页 → 看到作者自我介绍和按日期排列的所有文章 → 点进阅读全文（公开）。
2. **未登录浏览器**：访问 `/posts/new/` 或 `/posts/1/edit/` → 自动跳转登录页（需登录）。
3. **mina 登录**：发布一篇新文章 → 再编辑其标题并保存 → 同一篇文章显示新标题。
4. **kai 登录**：访问 mina 那篇文章的 `/posts/<id>/edit/` 并尝试提交 → 返回 403「无权编辑他人的文章」。

## 运行自动化测试

```bash
python manage.py test blogs
```

测试套件（`blogs/tests.py`）覆盖：模型四字段与排序、首页公开与按日期显示、全文免登录可读、访客新增/编辑/删除均被拦截、作者新建与编辑后数据持久化、非作者编辑/删除返回 403、admin 访问限制。

## 项目结构

```
Blog/
├── manage.py                  # 命令行入口
├── requirements.txt           # 锁定依赖版本
├── .gitignore                 # 忽略数据库、缓存、密钥等
├── .env.example               # 部署环境变量示例
├── Blog/                      # 项目配置
│   ├── settings.py            # 支持 DJANGO_SECRET_KEY / DEBUG / ALLOWED_HOSTS
│   ├── urls.py                # 根路由（admin + blogs）
│   ├── wsgi.py / asgi.py
└── blogs/                     # 博客应用
    ├── models.py              # BlogPost: title / text / date_added / owner + 扩展字段
    ├── forms.py               # NewPostForm / EditPostForm（5 个内容字段白名单）
    ├── views.py               # 首页、详情、新建、编辑、删除、登录登出
    ├── urls.py
    ├── admin.py
    ├── tests.py               # 自动化测试
    ├── management/commands/seed_posts.py
    └── templates/blogs/       # base / home / post_detail / post_form / login
```

## 提交 GitHub 前检查

- `db.sqlite3` 和 `__pycache__/` 已被 `.gitignore` 忽略，不要提交。
- 克隆后按「本地运行」三步即可还原：安装依赖 → migrate → seed_posts（或 createsuperuser）→ runserver。
- 若部署到非本机地址，参考 `.env.example` 设置 `DJANGO_SECRET_KEY`、`DJANGO_DEBUG=0`、`DJANGO_ALLOWED_HOSTS`。

## 评分与提交

成绩 =（代码 30 分 + 报告 70 分）× 答辩系数（0.6–1.0）。报告需包含页面流程、个人贡献，以及上述 1/3/4 三步的实际运行截图证据。
