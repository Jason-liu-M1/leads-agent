"""
外贸客户智能开发 Agent — 一键启动器
双击运行：自动启动后端（含前端托管）→ 自动打开浏览器 → 托盘图标常驻
右键托盘图标可退出，自动清理所有进程

架构：单端口模式，后端 FastAPI 同时托管前端静态文件，只需 8000 端口
"""

import os
import sys
import time
import signal
import subprocess
import webbrowser
import threading
from pathlib import Path

# ── 路径配置 ──
BASE_DIR = Path(__file__).parent.resolve()
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIST = BASE_DIR / "frontend" / "dist"
VENV_PYTHON = Path(r"C:\Users\lenovo\.workbuddy\binaries\python\envs\leads-agent\Scripts\python.exe")
VENV_UVICORN = Path(r"C:\Users\lenovo\.workbuddy\binaries\python\envs\leads-agent\Scripts\uvicorn.exe")
ENV_FILE = BACKEND_DIR / ".env"
APP_PORT = 8000

# ── 进程管理 ──
backend_process = None
tray_icon = None


def check_env():
    """检查 .env 文件是否存在，不存在则自动创建"""
    if not ENV_FILE.exists():
        example_file = BACKEND_DIR / ".env.example"
        if example_file.exists():
            import shutil
            shutil.copy2(str(example_file), str(ENV_FILE))
            print(f"[配置] 已从 .env.example 创建 .env 文件")
            print(f"[警告] 请编辑 .env 填入 API Key 后重新运行！")
            print(f"  文件位置: {ENV_FILE}")
            return False
        else:
            print(f"[警告] 未找到 .env 文件: {ENV_FILE}")
            return False
    return True


def check_api_keys():
    """检查 .env 中的 API Key 是否已配置"""
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    missing = []
    if "sk-" not in content and "OPENAI_API_KEY" not in content:
        pass  # 不强制检查
    for key_name in ["OPENAI_API_KEY", "GOOGLE_SEARCH_API_KEY"]:
        # 简单检查：值不是空也不是占位符
        for line in content.splitlines():
            if line.startswith(f"{key_name}="):
                value = line.split("=", 1)[1].strip()
                if not value or value.startswith("sk-...") or value == "...":
                    missing.append(key_name)
                break
    return missing


def start_backend():
    """启动 FastAPI 后端（含前端静态文件托管）"""
    global backend_process
    print("[启动] 正在启动应用服务...")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(BACKEND_DIR)

    backend_process = subprocess.Popen(
        [str(VENV_UVICORN), "app.main:app", "--host", "127.0.0.1", "--port", str(APP_PORT)],
        cwd=str(BACKEND_DIR),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    print(f"[启动] 服务进程 PID: {backend_process.pid}")


def wait_for_server(max_retries=30, interval=1):
    """等待服务就绪"""
    import urllib.request
    import urllib.error

    for i in range(max_retries):
        try:
            resp = urllib.request.urlopen(f"http://127.0.0.1:{APP_PORT}/health", timeout=2)
            if resp.status == 200:
                print(f"[就绪] 服务已启动 (耗时 {i+1}s)")
                return True
        except (urllib.error.URLError, ConnectionRefusedError, OSError):
            time.sleep(interval)
    print("[错误] 服务启动超时")
    return False


def open_browser():
    """打开浏览器"""
    print("[打开] 正在打开浏览器...")
    webbrowser.open(f"http://localhost:{APP_PORT}")


def cleanup():
    """清理所有子进程"""
    global backend_process
    print("[退出] 正在清理进程...")

    if backend_process and backend_process.poll() is None:
        try:
            backend_process.terminate()
            backend_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            backend_process.kill()
        except Exception:
            pass

    print("[退出] 已清理完毕")


def create_tray_icon():
    """创建系统托盘图标"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        import pystray

        def create_icon_image():
            """绘制托盘图标：蓝色圆角方块 + 白色信封图标"""
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            # 蓝色圆角背景
            draw.rounded_rectangle([4, 4, 60, 60], radius=12, fill="#1976d2")
            # 白色信封轮廓
            draw.rectangle([14, 22, 50, 44], outline="white", width=2)
            draw.line([(14, 22), (32, 35), (50, 22)], fill="white", width=2)
            return img

        def on_quit(icon, item):
            icon.stop()
            cleanup()
            sys.exit(0)

        def on_open(icon, item):
            open_browser()

        def on_api_docs(icon, item):
            webbrowser.open(f"http://localhost:{APP_PORT}/docs")

        icon = pystray.Icon(
            name="外贸Agent",
            icon=create_icon_image(),
            title="外贸客户智能开发 Agent — 运行中",
            menu=pystray.Menu(
                pystray.MenuItem("打开应用", on_open, default=True),
                pystray.MenuItem("API 文档", on_api_docs),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("退出", on_quit),
            ),
        )

        global tray_icon
        tray_icon = icon
        icon.run()

    except ImportError:
        print("[提示] 未安装 pystray/Pillow，托盘图标不可用")
        print("按 Ctrl+C 退出")


def main():
    print()
    print("  ╔══════════════════════════════════════╗")
    print("  ║   外贸客户智能开发 Agent  v1.0       ║")
    print("  ║   一键启动器                         ║")
    print("  ╚══════════════════════════════════════╝")
    print()

    # 1. 检查环境
    if not check_env():
        print()
        print("请先编辑 .env 文件填入 API Key 后再运行！")
        print(f"文件位置: {ENV_FILE}")
        input("按回车退出...")
        sys.exit(1)

    # 2. 检查关键依赖
    if not VENV_UVICORN.exists():
        print(f"[错误] 找不到 uvicorn: {VENV_UVICORN}")
        print("请先安装后端依赖")
        input("按回车退出...")
        sys.exit(1)

    if not FRONTEND_DIST.exists():
        print(f"[错误] 找不到前端构建文件: {FRONTEND_DIST}")
        print("请先运行: cd frontend && npm run build")
        input("按回车退出...")
        sys.exit(1)

    # 3. 提醒 API Key 状态
    missing_keys = check_api_keys()
    if missing_keys:
        print(f"[提示] 以下 API Key 尚未配置: {', '.join(missing_keys)}")
        print(f"  AI 搜索和开发信生成功能需要配置后才能使用")
        print(f"  请编辑: {ENV_FILE}")
        print()

    # 4. 注册退出信号
    def signal_handler(sig, frame):
        cleanup()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 5. 启动后端（同时托管前端）
    start_backend()

    # 6. 等待服务就绪
    if not wait_for_server():
        # 输出错误信息帮助排查
        if backend_process:
            stderr = backend_process.stderr.read().decode("utf-8", errors="replace")
            if stderr:
                print(f"[错误] 后端输出:\n{stderr[-500:]}")
        cleanup()
        input("服务启动失败，按回车退出...")
        sys.exit(1)

    # 7. 打开浏览器
    open_browser()

    # 8. 启动托盘图标
    print()
    print("  ┌──────────────────────────────────────┐")
    print(f"  │  应用已启动！                         │")
    print(f"  │  访问地址: http://localhost:{APP_PORT}     │")
    print(f"  │  右键托盘图标可退出                   │")
    print("  └──────────────────────────────────────┘")
    print()

    tray_thread = threading.Thread(target=create_tray_icon, daemon=True)
    tray_thread.start()

    # 主线程等待子进程
    try:
        while True:
            if backend_process and backend_process.poll() is not None:
                print("[警告] 服务进程意外退出")
                stderr = backend_process.stderr.read().decode("utf-8", errors="replace")
                if stderr:
                    print(f"[错误] {stderr[-500:]}")
                break
            time.sleep(2)
    except KeyboardInterrupt:
        pass

    cleanup()


if __name__ == "__main__":
    main()
