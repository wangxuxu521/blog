# Backend (FastAPI)

1. 创建并激活虚拟环境（Windows PowerShell）：

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. 安装依赖：

```powershell
pip install -r requirements.txt
```

3. 运行服务器：

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API: 简单的内存存储帖子 CRUD。
