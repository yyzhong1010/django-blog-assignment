# Django Blog

作者：王勇利　学号：2025681129  
课程：Python程序设计  
GitHub：<https://github.com/yyzhong1010/django-blog-assignment>

本项目完成 Django 教材练习 19-1 与 19-5：

- 创建名为 `Blog` 的 Django 项目，以及名为 `blogs` 的应用。
- `BlogPost` 模型包含标题、正文、添加时间和所属用户。
- 管理员后台支持查看、搜索、筛选、添加和修改帖子。
- 首页和详情页对所有访问者公开，并按添加时间从旧到新显示。
- 登录用户可以填写表单发布新帖子。
- 只有帖子作者本人可以打开并提交编辑表单；其他登录用户收到 404。

## 演示数据

本地演示数据库 `db.sqlite3` 已执行迁移和 `seed_demo`：

| 账号 | 身份 | 用途 |
| --- | --- | --- |
| `admin` | 超级用户 | 登录 `/admin/` 管理用户与帖子 |
| `alice` | 普通注册用户 | 验证发帖与编辑自己的帖子 |
| `bob` | 普通注册用户 | 验证不能编辑 Alice 的帖子 |

三个演示账号的本地密码均为 `BlogDemo2026!`。这些凭据仅用于课程演示，部署前必须更换。

演示帖子按添加时间排列：

1. `Welcome to the Blog`，作者 `admin`
2. `Building Forms with Django`，作者 `alice`
3. `Why Ownership Checks Matter`，作者 `bob`

如果重新克隆仓库或删除数据库，可以重新生成演示状态：

```powershell
python manage.py migrate
python manage.py seed_demo
```

## 运行

推荐 Python 3.12。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

打开：

- 公共首页：<http://127.0.0.1:8000/>
- 登录：<http://127.0.0.1:8000/accounts/login/>
- 管理员后台：<http://127.0.0.1:8000/admin/>
- 新建帖子：<http://127.0.0.1:8000/posts/new/>

## 路由与权限

| URL | 方法 | 访问者 | 行为 |
| --- | --- | --- | --- |
| `/` | GET | 所有人 | 按 `date_added` 升序显示所有帖子摘要 |
| `/posts/<id>/` | GET | 所有人 | 显示完整正文和作者 |
| `/posts/new/` | GET/POST | 已登录用户 | ModelForm 校验并保存，`owner=request.user` |
| `/posts/<id>/edit/` | GET/POST | 仅作者 | 按 `pk` 与 `owner` 联合查询，其他用户 404 |
| `/accounts/login/` | GET/POST | 未登录用户 | Django 登录表单 |
| `/accounts/logout/` | POST | 已登录用户 | Django 安全退出 |
| `/admin/` | GET/POST | 超级用户 | 管理 `BlogPost` 与用户 |

关键授权代码位于 `blogs/views.py`：

```python
post = get_object_or_404(BlogPost, pk=pk, owner=request.user)
form = BlogPostForm(request.POST or None, instance=post)
```

查询同时限制帖子 ID 和当前用户，因此在读取对象或处理 POST 数据之前就阻止越权编辑。

## 代码结构

```text
Django_Blog/
├── Blog/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── blogs/
│   ├── models.py             # BlogPost 与 owner 外键
│   ├── forms.py              # title/text 的 ModelForm
│   ├── views.py              # 公共读取、创建、作者专属编辑
│   ├── admin.py              # 后台列表、搜索、筛选
│   ├── urls.py
│   ├── migrations/0001_initial.py
│   ├── templates/            # base/home/detail/form/login
│   ├── static/blogs/style.css
│   ├── management/commands/seed_demo.py
│   └── tests.py
├── db.sqlite3                # 本地演示数据
├── manage.py
├── report/                   # 实验报告与运行截图
├── tools/                    # 页面和测试证据生成脚本
├── requirements.txt
└── requirements-dev.txt
```

## 模型

```python
class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
    )
```

`Meta.ordering` 固定为 `('date_added', 'id')`，首页也用相同顺序，确保时间相同的帖子仍有稳定顺序。

## 自动化测试

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test blogs -v 2
```

当前共 13 项测试，覆盖：

- 模型字符串、详情 URL 与后台注册。
- 公共首页和详情页。
- 首页时间顺序。
- 匿名用户访问发帖或编辑时重定向到登录页。
- 登录用户创建帖子并自动绑定作者。
- 空表单不写入数据库。
- 作者可以修改自己的帖子。
- 其他用户 GET/POST 编辑地址均为 404 且内容不变。
- 首页只为作者显示编辑链接。
- 登录页可渲染。
- 超级用户可以打开帖子列表和新增表单。

完整输出与截图见 `report/test_output.txt`、`report/figures/test_terminal.png`。

## 实验报告

- PDF：`report/Final_Report_Django_Blog.pdf`
- LaTeX 源码：`report/latex/main.tex`
- 页面截图：`report/figures/home_page.png`、`admin_posts.png`、`new_post_form.png`

报告正文控制在 5 页以内，包含任务分析、模型与权限设计、可复现步骤、13 项测试结果、页面截图、排错记录与反思。

## 实现环境

```text
Windows
Python 3.12.14
Django 5.2.20
SQLite
```

`DEBUG=True` 和开发用 SECRET_KEY 仅用于本地课程作业，不能直接用于生产部署。
