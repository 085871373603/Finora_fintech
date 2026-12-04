"""Kivy user interface for Finora. All records are synthetic and in-memory."""
from __future__ import annotations

import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

from .api_client import FinoraAPIClient
from .demo_data import initial_transactions, rupiah, summarize
from .security import ConfigurationError
from .settings import SettingsStore


BG = (0.035, 0.055, 0.09, 1)
PANEL = (0.075, 0.105, 0.15, 1)
PANEL_ALT = (0.095, 0.13, 0.18, 1)
GREEN = (0.20, 0.88, 0.62, 1)
GREEN_DARK = (0.06, 0.28, 0.23, 1)
WHITE = (0.94, 0.97, 1, 1)
MUTED = (0.58, 0.66, 0.76, 1)
RED = (1.0, 0.39, 0.43, 1)


def make_label(text, size=sp(14), color=WHITE, bold=False, height=None, halign="left"):
    widget = Label(
        text=text,
        font_size=size,
        color=color,
        bold=bold,
        halign=halign,
        valign="middle",
        size_hint_y=None,
        height=height or dp(28),
        shorten=False,
    )
    widget.bind(width=lambda inst, width: setattr(inst, "text_size", (max(0, width), None)))
    return widget


class Surface(BoxLayout):
    def __init__(self, color=PANEL, radius=18, **kwargs):
        super().__init__(**kwargs)
        self._surface_color = color
        self._surface_radius = dp(radius)
        with self.canvas.before:
            self._bg_color = Color(*self._surface_color)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._surface_radius])
        self.bind(pos=self._sync_surface, size=self._sync_surface)

    def _sync_surface(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size


class ActionButton(Button):
    def __init__(self, text, callback=None, color=GREEN, text_color=BG, height=46, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.size_hint_y = None
        self.height = dp(height)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = color
        self.color = text_color
        self.font_size = sp(14)
        self.bold = True
        if callback:
            self.bind(on_release=lambda *_: callback())


class FinoraRoot(BoxLayout):
    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", spacing=dp(10), padding=[dp(14), dp(10), dp(14), dp(10)], **kwargs)
        self.app = app
        self._draw_background()
        self.add_widget(self._header())
        self.manager = ScreenManager(transition=FadeTransition(duration=0.12))
        self.manager.app = app
        self.dashboard = DashboardScreen(name="dashboard")
        self.activity = ActivityScreen(name="activity")
        self.integration = IntegrationScreen(name="integration")
        self.manager.add_widget(self.dashboard)
        self.manager.add_widget(self.activity)
        self.manager.add_widget(self.integration)
        self.add_widget(self.manager)
        self.add_widget(self._navigation())

    def _draw_background(self):
        with self.canvas.before:
            Color(*BG)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
        self.bind(pos=lambda *_: setattr(self._bg, "pos", self.pos), size=lambda *_: setattr(self._bg, "size", self.size))

    def _header(self):
        box = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
        brand = make_label("◈  FINORA", sp(20), GREEN, True, dp(34))
        box.add_widget(brand)
        box.add_widget(make_label("FINTECH • DEMO", sp(10), MUTED, True, dp(28), "right"))
        return box

    def _navigation(self):
        nav = Surface(color=PANEL, radius=18, size_hint_y=None, height=dp(60), padding=[dp(5), dp(5)], spacing=dp(4))
        for title, screen in [("Ringkasan", "dashboard"), ("Aktivitas", "activity"), ("Integrasi", "integration")]:
            button = Button(text=title, background_normal="", background_color=(0, 0, 0, 0), color=MUTED, font_size=sp(12), bold=True)
            button.bind(on_release=lambda _btn, target=screen: self.open_screen(target))
            nav.add_widget(button)
        return nav

    def open_screen(self, name):
        self.manager.current = name
        if name == "dashboard":
            self.dashboard.refresh()
        elif name == "activity":
            self.activity.refresh()
        elif name == "integration":
            self.integration.refresh()


class BasePage(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.content = BoxLayout(orientation="vertical", spacing=dp(12), padding=[0, dp(2), 0, dp(18)], size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        self.add_widget(self.scroll)

    def heading(self, title, subtitle):
        self.content.add_widget(make_label(title, sp(21), WHITE, True, dp(34)))
        self.content.add_widget(make_label(subtitle, sp(12), MUTED, False, dp(25)))


class DashboardScreen(BasePage):
    def on_pre_enter(self, *_):
        self.refresh()

    def refresh(self):
        if not hasattr(self, "content"):
            return
        self.content.clear_widgets()
        data = summarize(self.manager.app.demo_transactions)
        self.heading("Keuangan lebih terarah", "Pantau arus uang dalam satu tampilan.")

        hero = Surface(orientation="vertical", padding=dp(18), spacing=dp(8), size_hint_y=None, height=dp(166), color=(0.07, 0.23, 0.22, 1))
        hero.add_widget(make_label("TOTAL SALDO DEMO", sp(11), (0.72, 0.94, 0.86, 1), True, dp(22)))
        hero.add_widget(make_label(rupiah(data["balance"]), sp(29), WHITE, True, dp(42)))
        hero.add_widget(make_label("Data simulasi • tidak mewakili rekening asli", sp(11), (0.72, 0.94, 0.86, 1), False, dp(22)))
        hero.add_widget(make_label("●  MODE OFFLINE", sp(10), GREEN, True, dp(22)))
        self.content.add_widget(hero)

        row = BoxLayout(size_hint_y=None, height=dp(106), spacing=dp(10))
        for title, amount, tint in [("Pemasukan demo", data["income"], GREEN), ("Pengeluaran demo", data["expense"], RED)]:
            card = Surface(orientation="vertical", padding=dp(12), spacing=dp(6))
            card.add_widget(make_label(title, sp(11), MUTED, False, dp(22)))
            card.add_widget(make_label(rupiah(amount), sp(16), tint, True, dp(30)))
            card.add_widget(make_label("Periode simulasi", sp(10), MUTED, False, dp(18)))
            row.add_widget(card)
        self.content.add_widget(row)

        self.content.add_widget(make_label("Akses cepat", sp(15), WHITE, True, dp(28)))
        quick = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        quick.add_widget(ActionButton("Lihat aktivitas", lambda: self.manager.app.root_widget.open_screen("activity")))
        quick.add_widget(ActionButton("Atur koneksi API", lambda: self.manager.app.root_widget.open_screen("integration"), color=PANEL_ALT, text_color=WHITE))
        self.content.add_widget(quick)

        self.content.add_widget(make_label("Aktivitas terbaru", sp(15), WHITE, True, dp(28)))
        for item in self.manager.app.demo_transactions[:3]:
            self.content.add_widget(TransactionRow(item))

        note = make_label("Informasi penting: aplikasi ini adalah cangkang/demo. Tidak ada rekening, pembayaran, transfer, atau data bank sungguhan yang diproses.", sp(11), MUTED, False, dp(56))
        self.content.add_widget(note)


class TransactionRow(Surface):
    def __init__(self, item, **kwargs):
        super().__init__(orientation="horizontal", padding=[dp(12), dp(7)], spacing=dp(8), size_hint_y=None, height=dp(65), color=PANEL, **kwargs)
        info = BoxLayout(orientation="vertical", spacing=dp(1))
        info.add_widget(make_label(item.get("title", "Aktivitas"), sp(13), WHITE, True, dp(24)))
        info.add_widget(make_label(f'{item.get("category", "Lainnya")} • {item.get("date", "Baru saja")}', sp(10), MUTED, False, dp(20)))
        self.add_widget(info)
        sign = "+" if item.get("kind") == "income" else "−"
        tint = GREEN if item.get("kind") == "income" else RED
        self.add_widget(make_label(f"{sign}{rupiah(item.get('amount', 0))}", sp(12), tint, True, dp(28), "right"))


class ActivityScreen(BasePage):
    def on_pre_enter(self, *_):
        self.refresh()

    def refresh(self):
        if not hasattr(self, "content"):
            return
        self.content.clear_widgets()
        self.heading("Aktivitas", "Catatan simulasi tersimpan sementara di memori aplikasi.")
        self.content.add_widget(ActionButton("+ Tambah transaksi demo", self.open_add_popup))
        for item in self.manager.app.demo_transactions:
            self.content.add_widget(TransactionRow(item))
        self.content.add_widget(make_label("Catatan demo akan kembali ke data awal setelah aplikasi ditutup. Tidak ada transaksi nyata.", sp(11), MUTED, False, dp(48)))

    def open_add_popup(self):
        body = BoxLayout(orientation="vertical", spacing=dp(9), padding=dp(14))
        body.add_widget(make_label("Buat catatan simulasi", sp(17), WHITE, True, dp(30)))
        kind = Spinner(text="Pemasukan", values=("Pemasukan", "Pengeluaran"), size_hint_y=None, height=dp(44), background_color=PANEL_ALT, color=WHITE)
        title = TextInput(hint_text="Keterangan", multiline=False, size_hint_y=None, height=dp(44), background_color=PANEL_ALT, foreground_color=WHITE, hint_text_color=MUTED, cursor_color=GREEN)
        amount = TextInput(hint_text="Nominal (angka, contoh 150000)", multiline=False, input_filter="int", size_hint_y=None, height=dp(44), background_color=PANEL_ALT, foreground_color=WHITE, hint_text_color=MUTED, cursor_color=GREEN)
        error = make_label("", sp(11), RED, False, dp(22))
        body.add_widget(kind)
        body.add_widget(title)
        body.add_widget(amount)
        body.add_widget(error)
        popup = Popup(title="Transaksi demo", content=body, size_hint=(0.92, None), height=dp(350), auto_dismiss=True, separator_color=GREEN)

        def save():
            name = title.text.strip()
            raw_amount = amount.text.strip()
            if not name:
                error.text = "Keterangan wajib diisi."
                return
            try:
                value = int(raw_amount)
                if value <= 0 or value > 1_000_000_000_000:
                    raise ValueError
            except ValueError:
                error.text = "Nominal harus lebih dari 0 dan maksimal 1 triliun."
                return
            self.manager.app.demo_transactions.insert(0, {
                "title": name[:60],
                "category": "Pemasukan" if kind.text == "Pemasukan" else "Pengeluaran",
                "amount": value,
                "kind": "income" if kind.text == "Pemasukan" else "expense",
                "date": "Baru saja",
            })
            popup.dismiss()
            self.refresh()

        body.add_widget(ActionButton("Simpan simulasi", save))
        popup.open()


class IntegrationScreen(BasePage):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.api_client = FinoraAPIClient()
        self._test_running = False
        self.url_input = None
        self.client_input = None
        self.token_input = None
        self.status_label = None

    def refresh(self):
        if not hasattr(self, "content"):
            return
        current = self.manager.app.settings_store.load()
        self.content.clear_widgets()
        self.heading("Integrasi server", "Konfigurasi endpoint API untuk integrasi di tahap berikutnya.")

        info = Surface(orientation="vertical", padding=dp(14), spacing=dp(7), size_hint_y=None, height=dp(142), color=(0.08, 0.18, 0.20, 1))
        info.add_widget(make_label("ARSITEKTUR AMAN", sp(12), GREEN, True, dp(24)))
        info.add_widget(make_label("Aplikasi Android → HTTPS API → Server PHP → MySQL privat", sp(13), WHITE, True, dp(44)))
        info.add_widget(make_label("Jangan hubungkan APK langsung ke MySQL. Kredensial database hanya berada di server.", sp(11), MUTED, False, dp(42)))
        self.content.add_widget(info)

        self.content.add_widget(make_label("Alamat dasar API (wajib HTTPS)", sp(12), WHITE, True, dp(24)))
        self.url_input = self._input("https://api.domainanda.com", current.get("api_base_url", ""))
        self.content.add_widget(self.url_input)
        self.content.add_widget(make_label("Client ID (opsional)", sp(12), WHITE, True, dp(24)))
        self.client_input = self._input("finora-mobile", current.get("client_id", ""))
        self.content.add_widget(self.client_input)
        self.content.add_widget(make_label("Access token (opsional, sementara)", sp(12), WHITE, True, dp(24)))
        self.token_input = self._input("Token untuk pengujian endpoint", "", password=True)
        self.content.add_widget(self.token_input)

        self.content.add_widget(ActionButton("Simpan konfigurasi", self.save_config))
        self.content.add_widget(ActionButton("Uji koneksi endpoint /health", self.test_connection, color=PANEL_ALT, text_color=WHITE))
        self.status_label = make_label("Belum terhubung • Mode demo aktif", sp(12), GREEN, True, dp(44))
        self.content.add_widget(self.status_label)

        security = Surface(orientation="vertical", padding=dp(13), spacing=dp(5), size_hint_y=None, height=dp(170))
        security.add_widget(make_label("PERLINDUNGAN DATA", sp(12), GREEN, True, dp(23)))
        security.add_widget(make_label("• HTTPS dan verifikasi sertifikat TLS wajib aktif.\n• Token tidak disimpan ke file konfigurasi.\n• URL dan Client ID disimpan di direktori privat aplikasi.\n• Request memakai timeout dan tidak mengikuti redirect.\n• Tidak ada data transaksi demo yang dikirim ke server.", sp(11), MUTED, False, dp(120)))
        self.content.add_widget(security)

        self.content.add_widget(make_label("Endpoint yang diuji: GET {API_BASE_URL}/health", sp(10), MUTED, False, dp(22)))
        self.content.add_widget(make_label("API belum disediakan? Tidak masalah. Dashboard dan aktivitas demo tetap dapat digunakan tanpa koneksi.", sp(11), MUTED, False, dp(48)))

    def _input(self, hint, value, password=False):
        field = TextInput(
            text=value,
            hint_text=hint,
            multiline=False,
            password=password,
            size_hint_y=None,
            height=dp(46),
            padding=[dp(12), dp(12)],
            background_normal="",
            background_active="",
            background_color=PANEL_ALT,
            foreground_color=WHITE,
            hint_text_color=MUTED,
            cursor_color=GREEN,
            font_size=sp(13),
        )
        return field

    def save_config(self):
        try:
            self.manager.app.settings_store.save(self.url_input.text, self.client_input.text)
            self.status_label.text = "Konfigurasi tersimpan • Server belum diuji"
            self.status_label.color = GREEN
        except ConfigurationError as exc:
            self.status_label.text = str(exc)
            self.status_label.color = RED

    def test_connection(self):
        if self._test_running:
            return
        try:
            config = self.manager.app.settings_store.save(self.url_input.text, self.client_input.text)
        except ConfigurationError as exc:
            self.status_label.text = str(exc)
            self.status_label.color = RED
            return
        token = self.token_input.text.strip()
        self._test_running = True
        self.status_label.text = "Menguji koneksi HTTPS…"
        self.status_label.color = MUTED

        def worker():
            try:
                result = self.api_client.check_health(config["api_base_url"], config["client_id"], token)
                message = f"Terhubung • HTTP {result.status_code} • {result.message}"
                success = True
            except Exception as exc:  # show safe, concise failure without headers/token
                message = self._safe_error(exc)
                success = False
            Clock.schedule_once(lambda _dt: self._finish_test(message, success), 0)

        threading.Thread(target=worker, daemon=True, name="finora-api-health").start()

    @staticmethod
    def _safe_error(exc):
        if isinstance(exc, ConfigurationError):
            return str(exc)
        if isinstance(exc, (ConnectionError, TimeoutError)):
            return str(exc)
        return "Koneksi gagal. Periksa URL, jaringan, sertifikat TLS, dan status server."

    def _finish_test(self, message, success):
        self._test_running = False
        self.status_label.text = message
        self.status_label.color = GREEN if success else RED
        # Access token deliberately cleared after a single connection attempt.
        if self.token_input:
            self.token_input.text = ""


class FinoraApp(App):
    title = "Finora FinTech"

    def build(self):
        Window.clearcolor = BG
        Window.softinput_mode = "below_target"
        self.demo_transactions = initial_transactions()
        self.settings_store = SettingsStore(self.user_data_dir)
        self.root_widget = FinoraRoot(self)
        return self.root_widget
