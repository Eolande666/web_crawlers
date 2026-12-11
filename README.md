# 爬虫与评论分析实验

包含两个独立子项目：

- `dayilixiang/`：商品评论采集、Excel 数据分析及 Flask 展示页面。
- `images_get/api/`：Unsplash 图片下载 Notebook。


## 功能概览

| 子项目 | 输入 | 主要功能 |
| --- | --- | --- |
| 评论采集与分析 | 有效请求参数、商品评论 Excel | 评论采集、统计分析、图表与网页展示 |
| 图片下载 | Unsplash API key、检索条件 | 图片检索与批量下载 |

建议先分别运行采集或下载脚本，确认输入数据后再启动分析与展示。两个子项目可独立使用；登录信息和 API key 由使用者在本机配置。

## 安装

```bash
python -m pip install -r requirements.txt
```

## 评论采集与展示

`dayilixiang/spider.py` 从环境变量读取 `TMALL_COOKIE`、`TMALL_REQUEST_URL`、`TMALL_SIGN`。请求时间戳与参数依赖当前有效会话，原实验中的其他参数需要相应更新；历史接口不能保证仍可用。仅采集获准访问的数据。

```bash
cd dayilixiang
python spider.py
# 自行准备所需的 data.xlsx 等输入数据后运行：
python web.py
```

`FLASK_SECRET_KEY` 可通过环境变量设置；未设置时每次启动生成临时密钥。Web 页面为本地课程实验，用户数据库采用原有设计，未作为互联网服务进行加固。

## 图片下载

```bash
jupyter notebook images_get/api/api.ipynb
```

Notebook 会提示输入 API key；`config.py` 则从 `UNSPLASH_ACCESS_KEY` 环境变量读取。示例配置见 `.env.example`，代码不会自动加载该文件，需由 shell 或启动工具设置环境变量。

Cookie、API 密钥、Notebook 输出、用户数据库、评论 Excel、分析结果和下载记录均不包含在发布版中。原始源文件保存在本机项目目录。
