# build_backend.py
import PyInstaller.__main__
import platform
import os
import shutil

def get_target_triple():
    arch = platform.machine().lower()
    sys = platform.system().lower()
    if sys == "darwin":
        return f"{'aarch64' if arch == 'arm64' else 'x86_64'}-apple-darwin"
    elif sys == "windows":
        return "x86_64-pc-windows-msvc"
    else:
        return "x86_64-unknown-linux-gnu"

triple = get_target_triple()
bin_dir = os.path.join("src-tauri", "binaries")
os.makedirs(bin_dir, exist_ok=True)
base_name = "juniorclimbs-api"
out_name = f"{base_name}-{triple}"

print(f"[Build] Compiling FastAPI backend for target: {triple}")

PyInstaller.__main__.run([
    "backend/main.py",
    "--name", base_name,
    "--onefile",
    "--noconsole",
    "--clean",
    "--distpath", bin_dir,
    "--hidden-import", "uvicorn.logging",
    "--hidden-import", "uvicorn.loops",
    "--hidden-import", "uvicorn.loops.auto",
    "--hidden-import", "uvicorn.protocols",
    "--hidden-import", "uvicorn.protocols.http",
    "--hidden-import", "uvicorn.protocols.http.auto",
    "--hidden-import", "uvicorn.protocols.websockets",
    "--hidden-import", "uvicorn.protocols.websockets.auto",
    "--hidden-import", "uvicorn.lifespan",
    "--hidden-import", "uvicorn.lifespan.on",
    "--hidden-import", "sqlalchemy.ext.baked",
    "--hidden-import", "pydantic.validators",
])

is_windows = platform.system().lower() == "windows"
src_file = os.path.join(bin_dir, f"{base_name}.exe" if is_windows else base_name)
dst_file = os.path.join(bin_dir, f"{out_name}.exe" if is_windows else out_name)

if os.path.exists(src_file):
    if os.path.exists(dst_file):
        os.remove(dst_file)
    os.rename(src_file, dst_file)
    print(f"[Build] Success. Sidecar payload staged at: {dst_file}")

print("[Build] Run `npm run tauri build` to compile the final double-click desktop executable.")