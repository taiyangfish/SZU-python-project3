from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    """一篇博客文章，归属于某个作者用户。"""

    title = models.CharField(max_length=200, verbose_name="文章标题")
    text = models.TextField(verbose_name="正文")
    summary = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="摘要",
        help_text="用于首页卡片展示，留空则自动截取正文前 200 字",
    )
    category = models.CharField(max_length=50, blank=True, verbose_name="分类")
    views = models.PositiveIntegerField(default=0, verbose_name="阅读量")
    cover = models.URLField(blank=True, verbose_name="封面图链接", help_text="可选，图片 URL")
    is_featured = models.BooleanField(default=False, verbose_name="精选")
    date_added = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="作者",
    )

    class Meta:
        ordering = ["-date_added"]  # 首页按发布时间倒序排列
        verbose_name = "博客文章"
        verbose_name_plural = "博客文章"

    def __str__(self):
        return self.title

    def display_summary(self):
        return self.summary or (self.text[:200] + "…" if len(self.text) > 200 else self.text)
