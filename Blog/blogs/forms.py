from django import forms

from .models import BlogPost


class BlogPostBaseForm(forms.ModelForm):
    """新建与编辑两个表单共用的字段白名单与控件配置。

    只允许编辑内容相关字段；date_added、owner、views 均由服务器维护。
    """

    class Meta:
        model = BlogPost
        fields = ["title", "category", "summary", "cover", "text"]
        labels = {
            "title": "文章标题",
            "category": "分类",
            "summary": "摘要（可选）",
            "cover": "封面图链接（可选）",
            "text": "正文内容",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "给这篇文章起个标题"}),
            "category": forms.TextInput(attrs={"placeholder": "例如：学习笔记 / 生活日常"}),
            "summary": forms.Textarea(attrs={"rows": 2, "placeholder": "一句话简介，留空会自动截取正文"}),
            "cover": forms.URLInput(attrs={"placeholder": "https://..."}),
            "text": forms.Textarea(attrs={"rows": 12, "placeholder": "在这里写正文..."}),
        }


class NewPostForm(BlogPostBaseForm):
    """表单一：新建文章，保存时由视图把 owner 设为当前登录用户。"""


class EditPostForm(BlogPostBaseForm):
    """表单二：编辑文章，绑定已有实例并更新同一篇文章。"""
