# Blog 项目

这是一个示例 Blog 项目，前端使用 Vue 3 + Vite，后端使用 FastAPI（Python）。

目录结构：

- `frontend`: Vue 前端
- `backend`: FastAPI 后端

## Docker 部署

本仓库包含用于生产部署的 Docker 配置（后端使用 uvicorn，前端通过 Nginx 托管构建产物并将 `/api` 代理到后端）。

构建并启动服务（在仓库根目录运行）：

```powershell
docker-compose build
docker-compose up -d
```

访问：

- 前端（已经构建并由 nginx 提供）：http://localhost:8080
- 后端（可直接访问，或通过 nginx 代理）：http://localhost:8000 或 http://localhost:8080/api

上传的文件将保存到 Docker 卷 `backend_static` 下，你可以通过 `docker-compose down` 时保留该卷。

快速开始（Windows PowerShell）：

1. 后端：

```powershell
cd backend
# 可选：创建虚拟环境并激活
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# 启动服务器
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端 API 运行在 http://localhost:8000

2. 前端：

```powershell
cd frontend
npm install
npm run dev
```

前端默认运行在 http://localhost:5173，并会请求后端 http://localhost:8000

说明：该项目为示例骨架，后端使用内存存储（重启后数据丢失）。可根据需要替换为数据库存储、添加认证、部署等。
