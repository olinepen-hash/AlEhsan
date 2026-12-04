import os
import re
import subprocess
import sys
import zipfile

SRC_HTML = "hospital_system.html"
MIN_HTML = "hospital_system.min.html"
ZIP_OUT = "AlEhsan_HTML_Updates.zip"
EXE_NAME = "AlEhsan_Hospital"
MAIN_SCRIPT = "main.py"
ICON_FILE = "icon.ico"


def minify_html_safe(html_text: str) -> str:
    """تقليص الأسطر الفارغة والمسافات الزائدة مع الحفاظ على بنية HTML وJS سليمة"""
    cleaned = re.sub(r"\n\s*\n+", "\n", html_text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned.strip()


def pack_html() -> str:
    if not os.path.exists(SRC_HTML):
        raise FileNotFoundError(f"لم يتم العثور على {SRC_HTML}")

    with open(SRC_HTML, "r", encoding="utf-8") as f:
        raw = f.read()

    minified = minify_html_safe(raw)
    with open(MIN_HTML, "w", encoding="utf-8") as f:
        f.write(minified)

    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(SRC_HTML, arcname=SRC_HTML)
        zf.write(MIN_HTML, arcname=MIN_HTML)

    return MIN_HTML


def build_exe(bundled_html: str) -> None:
    if not os.path.exists(MAIN_SCRIPT):
        raise FileNotFoundError(f"لم يتم العثور على {MAIN_SCRIPT}")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconsole",
        "--onefile",
        "--clean",
        "--name",
        EXE_NAME,
        "--add-data",
        f"{bundled_html};.",
    ]

    if os.path.exists(ICON_FILE):
        cmd.extend(["--icon", ICON_FILE])
    else:
        print(f"تنبيه: لم يتم العثور على {ICON_FILE}، سيتم البناء بالأيقونة الافتراضية.")

    cmd.append(MAIN_SCRIPT)
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    min_file = pack_html()
    print(f"تم ضغط HTML وحفظه في: {min_file} و {ZIP_OUT}")
    build_exe(min_file)
    print(f"تم بناء ملف EXE بنجاح: dist\\{EXE_NAME}.exe")