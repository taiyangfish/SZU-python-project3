"""Optional demo data for the assignment: two accounts + several rich posts.

Usage: python manage.py seed_posts
Safe to run more than once (it does not duplicate existing posts).
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from blogs.models import BlogPost

User = get_user_model()

DEMO_PASSWORD = "blog123456"

POSTS = [
    {
        "title": "我的第一篇博客",
        "category": "生活日常",
        "summary": "你好！这是我搭建个人博客后的第一篇文章，欢迎来到奶龙的小窝～",
        "text": (
            "你好！这是我搭建个人博客后的第一篇文章。\n\n"
            "这个站点使用 Django 编写，首页公开显示自我介绍和按日期排列的文章，"
            "访客无需登录就能阅读正文。\n\n"
            "希望以后能在这里记录下学习和生活中的点点滴滴，也欢迎常来做客～"
        ),
        "views": 128,
        "is_featured": True,
    },
    {
        "title": "Django 学习笔记：模型与表单",
        "category": "学习笔记",
        "summary": "记录 BlogPost 模型的字段设计，以及新建、编辑两个独立表单的实现思路。",
        "text": (
            "在这篇文章里，我记录了 BlogPost 模型的字段：title、text、date_added 和 owner。\n\n"
            "新建文章时，服务器会把 owner 设为当前登录用户；"
            "编辑文章时，视图会先核对登录用户是否是文章作者，再处理表单。\n\n"
            "这样的权限设计保证了每个人只能修改自己的文章。"
        ),
        "views": 96,
        "is_featured": True,
    },
    {
        "title": "Python 小技巧：列表推导式",
        "category": "学习笔记",
        "summary": "一行代码搞定循环，让代码更简洁、更 Pythonic。",
        "text": (
            "列表推导式是 Python 里非常优雅的写法。\n\n"
            "传统写法：\n"
            "squares = []\n"
            "for x in range(10):\n"
            "    squares.append(x * x)\n\n"
            "推导式写法：\n"
            "squares = [x * x for x in range(10)]\n\n"
            "简洁又高效，强烈推荐在日常代码里多多使用。"
        ),
        "views": 74,
        "is_featured": False,
    },
    {
        "title": "我的一天：咖啡与代码",
        "category": "生活日常",
        "summary": "记录一个普通程序员的一天，从一杯咖啡开始。",
        "text": (
            "早上的一杯咖啡，是我一天写代码的启动仪式。\n\n"
            "上午处理需求、写功能；下午修 bug、做测试；晚上整理笔记、写写博客。\n\n"
            "平凡的一天，也是充实的一天。"
        ),
        "views": 58,
        "is_featured": False,
    },
    {
        "title": "Git 常用命令速查",
        "category": "工具",
        "summary": "整理几个最常用的 Git 命令，方便随时查阅。",
        "text": (
            "git init          初始化仓库\n"
            "git add .         暂存所有改动\n"
            "git commit -m \"...\"  提交\n"
            "git push          推送到远程\n"
            "git status        查看状态\n"
            "git log           查看历史\n\n"
            "熟练这些命令，就能应付日常开发的大部分场景。"
        ),
        "views": 45,
        "is_featured": False,
    },
    {
        "title": "我的开发环境搭建记录",
        "category": "工具",
        "summary": "从零配置 Python + VS Code + Django 开发环境。",
        "text": (
            "一、安装 Python，勾选加入 PATH。\n"
            "二、安装 VS Code 并安装 Python 插件。\n"
            "三、pip install Django 安装框架。\n"
            "四、django-admin startproject 创建项目。\n\n"
            "到此，一个可用的开发环境就搭建完成啦。"
        ),
        "views": 39,
        "is_featured": False,
    },
]


class Command(BaseCommand):
    help = "Create demo accounts (Dawn, mina, kai) and rich blog posts owned by Dawn; safe to re-run."

    def handle(self, *args, **options):
        dawn, created = User.objects.get_or_create(
            username="Dawn", defaults={"is_staff": True, "is_superuser": True}
        )
        if created:
            dawn.set_password(DEMO_PASSWORD)
            dawn.save()
            self.stdout.write("Created superuser: Dawn / " + DEMO_PASSWORD)

        mina, created = User.objects.get_or_create(username="mina")
        if created:
            mina.set_password(DEMO_PASSWORD)
            mina.save()
            self.stdout.write("Created user: mina / " + DEMO_PASSWORD)

        kai, created = User.objects.get_or_create(username="kai")
        if created:
            kai.set_password(DEMO_PASSWORD)
            kai.save()
            self.stdout.write("Created user: kai / " + DEMO_PASSWORD)

        created_count = 0
        for data in POSTS:
            if not BlogPost.objects.filter(title=data["title"]).exists():
                BlogPost.objects.create(owner=dawn, **data)
                created_count += 1
                self.stdout.write("Created post: " + data["title"])

        self.stdout.write(self.style.SUCCESS(f"Demo data ready. (新增 {created_count} 篇)"))
