# -*- coding: utf-8 -*-
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


HOSPITAL_NAME = "مستشفى الإحسان"
DEFAULT_APP_NAME = "AlehsanHospitalERP"


def get_project_root() -> Path:
    return Path(__file__).resolve().parent


def find_html_file(root: Path) -> Path:
    for name in ("hospital_system.html", "index.html"):
        candidate = root / name
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "لم يتم العثور على hospital_system.html أو index.html في مجلد المشروع."
    )


def ensure_pyinstaller() -> None:
    try:
        import PyInstaller  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "مكتبة PyInstaller غير مثبتة. ثبّتها عبر الأمر: pip install pyinstaller"
        ) from exc


def run_pyinstaller(
    root: Path,
    entry_script: Path,
    html_file: Path,
    app_name: str,
    onefile: bool,
    console: bool,
) -> Path:
    dist_dir = root / "dist"
    build_dir = root / "build"

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name",
        app_name,
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(build_dir),
        "--add-data",
        f"{html_file}{':' if not sys.platform.startswith('win') else ';'}.",
    ]

    if onefile:
        cmd.append("--onefile")
    else:
        cmd.append("--onedir")

    if not console:
        cmd.append("--noconsole")

    # تضمين hidden-import شائع مع pywebview
    cmd.extend(["--hidden-import", "webview"])
    cmd.append(str(entry_script))

    subprocess.run(cmd, cwd=str(root), check=True)

    if onefile:
        exe_name = f"{app_name}.exe" if sys.platform.startswith("win") else app_name
        exe_path = dist_dir / exe_name
        if not exe_path.exists():
            raise FileNotFoundError(f"لم يتم العثور على الملف التنفيذي الناتج: {exe_path}")
        return exe_path

    folder_path = dist_dir / app_name
    if not folder_path.exists():
        raise FileNotFoundError(f"لم يتم العثور على مجلد البناء الناتج: {folder_path}")
    return folder_path


def write_utf8_readme(target_dir: Path, app_name: str, html_name: str, onefile: bool) -> Path:
    exe_label = f"{app_name}.exe" if sys.platform.startswith("win") else app_name
    run_hint = (
        f"شغّل الملف `{exe_label}` مباشرة."
        if onefile
        else f"ادخل إلى مجلد `{app_name}` وشغّل `{exe_label}`."
    )
    readme_text = (
        f"# حزمة تشغيل {HOSPITAL_NAME}\n\n"
        f"- **ملف الواجهة المضمّن:** `{html_name}` (ترميز UTF-8)\n"
        f"- **طريقة التشغيل:** {run_hint}\n"
        f"- **النسخ الاحتياطية:** يتم إنشاؤها تلقائيًا داخل مجلد `backups` بترميز UTF-8.\n"
    )
    readme_path = target_dir / "README_RELEASE.txt"
    readme_path.write_text(readme_text, encoding="utf-8")
    return readme_path


def package_release(
    root: Path,
    artifact_path: Path,
    html_file: Path,
    app_name: str,
    version: str,
    onefile: bool,
) -> Path:
    releases_dir = root / "releases"
    releases_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    pkg_name = f"{app_name}_v{version}_{stamp}"
    stage_dir = releases_dir / pkg_name
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    if onefile:
        shutil.copy2(artifact_path, stage_dir / artifact_path.name)
    else:
        shutil.copytree(artifact_path, stage_dir / artifact_path.name)

    # إرفاق نسخة مرجعية من ملف HTML بترميز UTF-8 ومجلد backups فارغ منظم
    shutil.copy2(html_file, stage_dir / html_file.name)
    (stage_dir / "backups").mkdir(exist_ok=True)
    write_utf8_readme(stage_dir, app_name, html_file.name, onefile)

    manifest = {
        "hospital_name": HOSPITAL_NAME,
        "app_name": app_name,
        "version": version,
        "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "mode": "onefile" if onefile else "onedir",
        "encoding": "UTF-8",
    }
    (stage_dir / "release_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    zip_path = releases_dir / f"{pkg_name}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in stage_dir.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(stage_dir))

    return zip_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="بناء حزمة إصدار نظام مستشفى الإحسان عبر PyInstaller"
    )
    parser.add_argument("--name", default=DEFAULT_APP_NAME, help="اسم التطبيق الناتج")
    parser.add_argument("--ver", default="1.0.0", help="رقم الإصدار")
    parser.add_argument("--entry", default="main.py", help="ملف نقطة البداية في بايثون")
    parser.add_argument(
        "--onedir",
        action="store_true",
        help="بناء كمجلد بدلاً من ملف واحد (--onefile هو الافتراضي)",
    )
    parser.add_argument(
        "--console",
        action="store_true",
        help="إظهار نافذة الطرفية أثناء التشغيل لتتبع السجلات",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = get_project_root()
    entry_script = root / args.entry

    if not entry_script.exists():
        raise FileNotFoundError(f"ملف التشغيل غير موجود: {entry_script}")

    ensure_pyinstaller()
    html_file = find_html_file(root)
    onefile = not args.onedir

    print(f"جارٍ بناء {args.name} (الإصدار {args.ver})...")
    artifact = run_pyinstaller(
        root=root,
        entry_script=entry_script,
        html_file=html_file,
        app_name=args.name,
        onefile=onefile,
        console=args.console,
    )

    zip_file = package_release(
        root=root,
        artifact_path=artifact,
        html_file=html_file,
        app_name=args.name,
        version=args.ver,
        onefile=onefile,
    )

    print("اكتمل البناء وتجهيز حزمة الإصدار بنجاح.")
    print(f"ملف الحزمة المضغوطة: {zip_file}")


if __name__ == "__main__":
    main()