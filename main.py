import os
import sys
import webview


def resource_path(relative_path: str) -> str:
    """إرجاع المسار الصحيح للملف سواء أثناء التطوير أو داخل ملف EXE المجمّع"""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


if __name__ == "__main__":
    html_path = resource_path("hospital_system.html")
    if not os.path.exists(html_path):
        raise FileNotFoundError(f"لم يتم العثور على الملف: {html_path}")

    url = "file:///" + html_path.replace("\\", "/")
    webview.create_window(
        title="مستشفى الإحسان - نظام الإدارة",
        url=url,
        width=1320,
        height=840,
        min_size=(380, 600),
    )
    webview.start()