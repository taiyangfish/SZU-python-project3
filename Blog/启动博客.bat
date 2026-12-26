@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动个人博客（奶龙的小窝）……
echo 启动成功后，在浏览器打开： http://127.0.0.1:8000/
echo 关闭本窗口即可停止网站。
python manage.py runserver 127.0.0.1:8000
pause
