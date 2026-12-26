# 个人博客（Project 3 · Django）

深圳大学《Python 程序设计》项目三：基于 Django 的个人博客网站。  
GitHub 仓库：<https://github.com/taiyangfish/SZU-python-project3>

## 1. 环境要求

- Python 3.14（3.10 及以上亦可）
- Django 5.2.20（见 `requirements.txt`）
- 数据库使用 SQLite，无需单独安装，也无需虚拟环境

## 2. 一键复现（4 步）

在项目根目录执行：

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_posts
python manage.py runserver
```

终端出现 `Starting development server at http://127.0.0.1:8000/` 即成功：

- 首页：<http://127.0.0.1:8000/>
- 管理后台：<http://127.0.0.1:8000/admin/>

`seed_posts` 会幂等创建 3 个演示账号与 6 篇作者为 Dawn 的示例文章，重复执行不会重复生成。  
若想按作业要求手动建号：跳过 `seed_posts`，执行 `python manage.py createsuperuser`，再登录 `/admin/` 添加至少两篇短文。

演示账号（密码均为 `blog123456`）：

| 账号   | 身份   | 用途                      |
| ---- | ---- | ----------------------- |
| Dawn | 超级用户 | 6 篇示例文章作者，可进入 `/admin/` |
| mina | 普通用户 | 发布文章并编辑自己的文章            |
| kai  | 普通用户 | 越权编辑演示（返回 403）          |

在 VS Code 中也可按 `Ctrl+Shift+B` 运行任务「启动博客网站 (runserver)」，或直接双击 `启动博客.bat`。

## 3. 页面流程与权限验证

| 身份   | 操作                                  | 预期结果                     |
| ---- | ----------------------------------- | ------------------------ |
| 访客   | 打开 `/` 与 `/posts/1/`                | 200，自我介绍、按日期排列的文章与全文公开可读 |
| 访客   | 访问 `/posts/new/` 或 `/posts/1/edit/` | 302 跳转 `/login/`         |
| mina | 登录后发布文章，再修改其标题并保存                   | 同一篇文章更新，作者仍为 mina        |
| kai  | 打开或提交 mina 文章的编辑页                   | HTTP 403，文章内容不变          |
| Dawn | 访问 `/admin/`                        | 200，可管理文章与用户             |

关键实现：`blogs/views.py` 的 `edit_post()` 在处理表单**之前**检查 `post.owner != request.user` 并立即返回 403；`new_post()` 用 `form.save(commit=False)` 将 `owner` 绑定为当前登录用户。

## 4. 运行测试

```bash
python manage.py test blogs
```

预期输出：`Found 17 test(s)` 与 `OK`，覆盖公开访问、访客写拦截、作者新建/编辑持久化、非作者 403、两个独立表单类等。  
辅助检查：`python manage.py check` 输出 `System check identified no issues (0 silenced.)`。

## 5. 项目结构

```
Blog/
├── manage.py                       # 命令行入口（无参数默认 runserver）
├── requirements.txt                # 锁定依赖 Django==5.2.20
├── .gitignore                      # 忽略 db.sqlite3 / __pycache__ / .venv
├── Blog/settings.py, urls.py       # 项目配置与根路由
└── blogs/
    ├── models.py                   # BlogPost: title/text/date_added/owner + 扩展字段
    ├── forms.py                    # NewPostForm / EditPostForm
    ├── views.py, urls.py, admin.py # 视图、路由、后台
    ├── tests.py                    # 17 项自动化测试
    ├── management/commands/seed_posts.py
    └── templates/blogs/ + static/blogs/img/
```

## 6. 说明

- 关键代码均附中文注释；`db.sqlite3` 已由 `.gitignore` 忽略，不会随仓库提交，克隆后按第 2 步即可完整还原运行结果。
- 实验报告与网站运行截图证据位于 `report/`，PDF 由 Overleaf 使用 XeLaTeX 编译生成。
