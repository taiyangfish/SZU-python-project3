from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Count, F, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EditPostForm, NewPostForm
from .models import BlogPost

AUTHOR_NAME = "Dawn"
AUTHOR_BIO = "记录 Python、Web 开发与实际项目中的学习笔记和踩坑经验，欢迎常来做客～"
AUTHOR_SKILLS = ["Python", "Django", "Web 开发", "学习笔记"]


def home(request):
    """公开首页：自我介绍 + 数据统计 + 精选文章 + 支持搜索和分类筛选的文章列表。"""
    posts = BlogPost.objects.select_related("owner").all()

    # 按关键词搜索标题或正文
    q = request.GET.get("q", "").strip()
    if q:
        posts = posts.filter(title__icontains=q) | posts.filter(
            text__icontains=q
        )

    # 按分类筛选
    category = request.GET.get("category", "").strip()
    if category:
        posts = posts.filter(category=category)

    featured = BlogPost.objects.filter(is_featured=True).select_related("owner")[:3]
    total_posts = BlogPost.objects.count()
    total_views = BlogPost.objects.aggregate(s=Sum("views"))["s"] or 0
    categories = (
        BlogPost.objects.exclude(category="")
        .values("category")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    return render(
        request,
        "blogs/home.html",
        {
            "posts": posts,
            "featured": featured,
            "total_posts": total_posts,
            "total_views": total_views,
            "categories": categories,
            "author_name": AUTHOR_NAME,
            "author_bio": AUTHOR_BIO,
            "author_skills": AUTHOR_SKILLS,
            "current_q": q,
            "current_category": category,
        },
    )


def post_detail(request, pk):
    """文章详情页：公开可读，每次访问阅读量加 1。"""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    BlogPost.objects.filter(pk=pk).update(views=F("views") + 1)
    post.refresh_from_db()
    related = (
        BlogPost.objects.filter(category=post.category)
        .exclude(pk=post.pk)
        .select_related("owner")[:3]
    )
    return render(request, "blogs/post_detail.html", {"post": post, "related": related})


@login_required
def new_post(request):
    """表单一：新建文章，并把作者（owner）设为当前登录用户。"""
    if request.method == "POST":
        form = NewPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "文章已发布。")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        form = NewPostForm()
    return render(request, "blogs/post_form.html", {"form": form, "mode": "new"})


@login_required
def edit_post(request, pk):
    """表单二：编辑已有文章。

    权限检查在处理表单之前执行，因此其他登录账号无法提交对别人文章的修改。
    """
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner != request.user:
        return HttpResponseForbidden(
            f"无权编辑他人的文章：当前登录账号 {request.user.get_username()} "
            f"不是作者 {post.owner.get_username()}（HTTP 403）。"
        )

    if request.method == "POST":
        form = EditPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()  # 更新同一篇文章，保留原 owner 与 date_added
            messages.success(request, "文章已更新。")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        form = EditPostForm(instance=post)
    return render(
        request, "blogs/post_form.html", {"form": form, "mode": "edit", "post": post}
    )


@require_POST
@login_required
def delete_post(request, pk):
    """可选功能：作者可以删除自己的文章。"""
    post = get_object_or_404(BlogPost, pk=pk)
    if post.owner != request.user:
        return HttpResponseForbidden("无权删除他人的文章。")
    post.delete()
    messages.success(request, "文章已删除。")
    return redirect("blogs:home")


class BlogLoginView(LoginView):
    template_name = "blogs/login.html"
    redirect_authenticated_user = True


class BlogLogoutView(LogoutView):
    next_page = "blogs:home"
