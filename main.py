import json
import threading
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout

KV = r"""
<RootUI>:
    orientation: "vertical"
    padding: "16dp"
    spacing: "10dp"
    canvas.before:
        Color:
            rgba: (0.025, 0.025, 0.03, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        orientation: "vertical"
        size_hint_y: None
        height: "58dp"
        Label:
            text: "[b]ICECYBER LAB[/b]"
            markup: True
            color: (1, .20, .22, 1)
            font_size: "24sp"
            halign: "left"
            text_size: self.size
        Label:
            text: "WEB SECURITY AUDITOR  |  v1.0"
            color: (.65, .65, .68, 1)
            font_size: "11sp"
            halign: "left"
            text_size: self.size

    Label:
        text: "AUTHORIZED LOCAL TESTING ONLY"
        size_hint_y: None
        height: "24dp"
        color: (1, .35, .35, 1)
        font_size: "11sp"

    Label:
        text: "Local target URL"
        size_hint_y: None
        height: "22dp"
        color: (.9, .9, .9, 1)
        halign: "left"
        text_size: self.size

    TextInput:
        id: target
        text: "http://localhost:8000"
        multiline: False
        size_hint_y: None
        height: "48dp"
        foreground_color: (1, 1, 1, 1)
        background_color: (.10, .08, .09, 1)
        cursor_color: (1, .25, .25, 1)
        padding: "12dp", "12dp"

    Button:
        text: "RUN SECURITY AUDIT"
        size_hint_y: None
        height: "50dp"
        background_normal: ""
        background_color: (.65, .06, .09, 1)
        color: (1, 1, 1, 1)
        bold: True
        on_release: root.start_audit()

    Label:
        id: status
        text: "Ready. Only test systems you own or are authorized to assess."
        size_hint_y: None
        height: "42dp"
        color: (.35, .85, .55, 1)
        font_size: "12sp"
        text_size: self.width, None
        halign: "left"
        valign: "middle"

    ScrollView:
        do_scroll_x: False
        Label:
            id: output
            text: "Audit results will appear here."
            size_hint_y: None
            height: self.texture_size[1] + dp(24)
            text_size: self.width - dp(12), None
            color: (.88, .88, .9, 1)
            font_size: "13sp"
            halign: "left"
            valign: "top"

    Label:
        text: "ICECYBER LAB • Local security review"
        size_hint_y: None
        height: "24dp"
        color: (.45, .45, .48, 1)
        font_size: "10sp"
"""

def validate_target(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Use an http:// or https:// URL.")
    if parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("Only localhost / 127.0.0.1 / ::1 targets are allowed.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")
    return parsed

class LocalOnlyRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_target(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def audit(url):
    validate_target(url)
    opener = urllib.request.build_opener(LocalOnlyRedirect())
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "ICECYBER-LAB-Local-Auditor/1.0"},
        method="GET"
    )
    with opener.open(req, timeout=5) as response:
        validate_target(response.geturl())
        headers = response.headers
        checks = [
            ("Content-Security-Policy", "Helps reduce content injection risk."),
            ("X-Content-Type-Options", "Helps prevent MIME sniffing."),
            ("X-Frame-Options", "Helps mitigate clickjacking."),
            ("Referrer-Policy", "Controls referrer information."),
            ("Permissions-Policy", "Controls browser feature permissions."),
            ("Strict-Transport-Security", "Enforces HTTPS in supporting browsers.")
        ]
        header_results = []
        for name, description in checks:
            value = headers.get(name)
            header_results.append({
                "name": name,
                "status": "PASS" if value else "REVIEW",
                "value": value or "Not detected",
                "description": description
            })

        cookies = []
        for cookie in (headers.get_all("Set-Cookie") or []):
            low = cookie.lower()
            cookies.append({
                "preview": cookie.split(";")[0][:60],
                "secure": "secure" in low,
                "httponly": "httponly" in low,
                "samesite": "samesite=" in low
            })

        passed = sum(x["status"] == "PASS" for x in header_results)
        passed += sum(c["secure"] and c["httponly"] and c["samesite"] for c in cookies)
        maximum = len(header_results) + len(cookies)

        return {
            "tool": "ICECYBER LAB",
            "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "target": url,
            "http_status": response.status,
            "server_header": headers.get("Server", "Not disclosed"),
            "cors_policy": headers.get("Access-Control-Allow-Origin", "Not set"),
            "security_score": passed,
            "maximum_score": maximum,
            "headers": header_results,
            "cookies": cookies
        }

class RootUI(BoxLayout):
    def start_audit(self):
        url = self.ids.target.text.strip()
        self.ids.status.text = "Running local audit..."
        self.ids.output.text = ""
        threading.Thread(target=self._worker, args=(url,), daemon=True).start()

    def _worker(self, url):
        try:
            report = audit(url)
            report_path = Path(App.get_running_app().user_data_dir) / "icecyber_security_report.json"
            report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

            lines = [
                "[b]AUDIT COMPLETE[/b]",
                f"HTTP status: {report['http_status']}",
                f"Server: {report['server_header']}",
                f"CORS: {report['cors_policy']}",
                "",
                "[b]SECURITY HEADERS[/b]"
            ]
            for item in report["headers"]:
                lines.append(f"{item['status']}  {item['name']}: {item['value']}")
            lines += ["", "[b]COOKIE REVIEW[/b]"]
            if not report["cookies"]:
                lines.append("No cookies detected.")
            for cookie in report["cookies"]:
                lines.append(
                    f"{cookie['preview']} | Secure={cookie['secure']} "
                    f"HttpOnly={cookie['httponly']} SameSite={cookie['samesite']}"
                )
            lines += [
                "",
                f"[b]SCORE: {report['security_score']}/{report['maximum_score']}[/b]",
                "JSON report saved in app's private storage:",
                str(report_path)
            ]
            Clock.schedule_once(lambda dt: self._show_result("\n".join(lines)), 0)
        except Exception as exc:
            message = f"Audit failed: {exc}"
            Clock.schedule_once(lambda dt: self._show_error(message), 0)

    def _show_result(self, text):
        self.ids.output.markup = True
        self.ids.output.text = text
        self.ids.status.text = "Audit finished. Review findings before making changes."

    def _show_error(self, message):
        self.ids.output.markup = False
        self.ids.output.text = message
        self.ids.status.text = "Audit could not be completed."

class ICECyberApp(App):
    def build(self):
        Builder.load_string(KV)
        return RootUI()

if __name__ == "__main__":
    ICECyberApp().run()
