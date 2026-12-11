import math
import os
import re
import shutil
import time

import qrcode as qr
from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line
from kivy.graphics.texture import Texture
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import (
    BooleanProperty,
    ColorProperty,
    NumericProperty,
    ObjectProperty,
    StringProperty,
)
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.dropdown import DropDown
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget
from kivy.utils import platform

# Optional premium font: fonts/Poppins-Regular.ttf + fonts/Poppins-SemiBold.ttf
_HERE = os.path.dirname(os.path.abspath(__file__))
_REG = os.path.join(_HERE, "fonts", "Poppins-Regular.ttf")
_BOLD = os.path.join(_HERE, "fonts", "Poppins-SemiBold.ttf")
if os.path.exists(_REG) and os.path.exists(_BOLD):
    LabelBase.register(name="Roboto", fn_regular=_REG, fn_bold=_BOLD)

KV = """
#:import dp kivy.metrics.dp
#:import Window kivy.core.window.Window

<DotsButton@ButtonBehavior+Widget>:
    size_hint: None, None
    size: dp(44), dp(44)
    canvas:
        Color:
            rgba: app.fg
        Ellipse:
            pos: self.center_x - dp(2.5), self.center_y + dp(8)
            size: dp(5), dp(5)
        Ellipse:
            pos: self.center_x - dp(2.5), self.center_y - dp(2.5)
            size: dp(5), dp(5)
        Ellipse:
            pos: self.center_x - dp(2.5), self.center_y - dp(13)
            size: dp(5), dp(5)

<Caption@Label>:
    size_hint_y: None
    height: dp(16)
    font_size: '11sp'
    bold: True
    color: app.hint
    halign: 'left'
    valign: 'middle'
    text_size: self.size

<Field@TextInput>:
    multiline: False
    write_tab: False
    size_hint_y: None
    height: dp(54)
    padding: [dp(16), (self.height - self.line_height) / 2, dp(16), 0]
    background_normal: ''
    background_active: ''
    background_color: 0, 0, 0, 0
    foreground_color: app.fg
    hint_text_color: app.hint
    cursor_color: app.accent
    selection_color: list(app.accent[:3]) + [.3]
    font_size: '16sp'
    canvas.before:
        Color:
            rgba: app.field
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]
        Color:
            rgba: app.accent if self.focus else app.line
        Line:
            rounded_rectangle: self.x, self.y, self.width, self.height, dp(14)
            width: dp(1.4) if self.focus else dp(1)

<GradButton@Button>:
    background_normal: ''
    background_down: ''
    background_color: 0, 0, 0, 0
    bold: True
    font_size: '16sp'
    color: 1, 1, 1, 1
    size_hint_y: None
    height: dp(56)
    canvas.before:
        Color:
            rgba: 1, 1, 1, (.85 if self.state == 'down' else 1)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(16)]
            texture: app.grad_tex

<ThemeTile@ButtonBehavior+BoxLayout>:
    mode: 'light'
    label: 'Light mode'
    selected: app.mode == self.mode
    orientation: 'vertical'
    padding: dp(10)
    spacing: dp(6)
    canvas.before:
        Color:
            rgba: app.field
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(16)]
        Color:
            rgba: app.accent if self.selected else app.line
        Line:
            rounded_rectangle: self.x, self.y, self.width, self.height, dp(16)
            width: dp(2) if self.selected else dp(1)
    ThemeIcon:
        kind: root.mode
    Label:
        text: root.label
        font_size: '14sp'
        bold: True
        color: app.accent if root.selected else app.fg
        size_hint_y: None
        height: dp(24)
        text_size: self.size
        halign: 'center'
        valign: 'middle'
        shorten: True

<ThemeDialog>:
    size_hint: None, None
    size: min(Window.width - dp(40), dp(340)), dp(250)
    background: ''
    background_color: 0, 0, 0, 0
    overlay_color: 0, 0, 0, .55
    BoxLayout:
        orientation: 'vertical'
        padding: dp(18)
        spacing: dp(12)
        canvas.before:
            Color:
                rgba: app.surface
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [dp(24)]
            Color:
                rgba: app.line
            Line:
                rounded_rectangle: self.x, self.y, self.width, self.height, dp(24)
                width: dp(1)
        Label:
            text: 'Appearance'
            bold: True
            font_size: '18sp'
            color: app.fg
            size_hint_y: None
            height: dp(28)
            text_size: self.size
            halign: 'left'
            valign: 'middle'
        BoxLayout:
            spacing: dp(12)
            ThemeTile:
                mode: 'light'
                label: 'Light mode'
                on_release: app.choose_theme('light', root)
            ThemeTile:
                mode: 'dark'
                label: 'Dark mode'
                on_release: app.choose_theme('dark', root)
        Label:
            text: 'Pick the look you like. It is saved while the app is open.'
            font_size: '12sp'
            color: app.hint
            size_hint_y: None
            height: dp(32)
            text_size: self.size
            halign: 'left'
            valign: 'middle'

<MainRoot>:
    orientation: 'vertical'
    canvas.before:
        Color:
            rgba: app.bg
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: dp(74)
        spacing: dp(12)
        padding: [max(dp(20), (self.width - dp(480)) / 2), dp(14), max(dp(14), (self.width - dp(480)) / 2), dp(8)]
        Image:
            source: app.logo_path
            size_hint: None, None
            size: dp(46), dp(46)
            pos_hint: {'center_y': .5}
            allow_stretch: True
            keep_ratio: True
        BoxLayout:
            orientation: 'vertical'
            Label:
                text: 'QR Code Maker'
                bold: True
                font_size: '20sp'
                color: app.fg
                text_size: self.size
                halign: 'left'
                valign: 'bottom'
            Label:
                text: 'BY SABBIR'
                bold: True
                font_size: '11sp'
                color: app.accent
                text_size: self.size
                halign: 'left'
                valign: 'top'
        DotsButton:
            pos_hint: {'center_y': .5}
            on_release: app.open_menu(self)

    ScrollView:
        bar_width: 0
        do_scroll_x: False
        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            spacing: dp(10)
            padding: [max(dp(20), (self.width - dp(480)) / 2), dp(8), max(dp(20), (self.width - dp(480)) / 2), dp(16)]

            Caption:
                text: 'LINK'
            BoxLayout:
                size_hint_y: None
                height: dp(54)
                spacing: dp(10)
                Field:
                    id: link_input
                    hint_text: 'Paste your link here'
                Button:
                    text: 'Paste'
                    bold: True
                    font_size: '14sp'
                    size_hint_x: None
                    width: dp(76)
                    background_normal: ''
                    background_down: ''
                    background_color: 0, 0, 0, 0
                    color: app.accent
                    on_release: app.paste(link_input)
                    canvas.before:
                        Color:
                            rgba: list(app.accent[:3]) + [.14]
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(14)]

            Caption:
                text: 'QR CODE NAME'
            Field:
                id: name_input
                hint_text: 'Type your QR code name'

            Widget:
                size_hint_y: None
                height: dp(4)

            GradButton:
                text: 'Generate QR code'
                on_release: app.generate(link_input.text)

            Label:
                text: app.status
                color: app.status_color
                font_size: '13sp'
                size_hint_y: None
                height: dp(28)
                text_size: self.size
                halign: 'center'
                valign: 'middle'
                shorten: True
                shorten_from: 'right'

            BoxLayout:
                size_hint_y: None
                height: min(self.width, dp(340))
                padding: dp(14)
                canvas.before:
                    Color:
                        rgba: (1, 1, 1, 1) if app.has_qr else app.field
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(22)]
                    Color:
                        rgba: app.line
                    Line:
                        rounded_rectangle: self.x, self.y, self.width, self.height, dp(22)
                        width: dp(1)
                FloatLayout:
                    Image:
                        id: qr_preview
                        allow_stretch: True
                        keep_ratio: True
                        nocache: True
                        opacity: 1 if app.has_qr else 0
                    Label:
                        text: 'Your QR code will appear here'
                        color: app.hint
                        font_size: '14sp'
                        text_size: self.width - dp(20), None
                        halign: 'center'
                        opacity: 0 if app.has_qr else 1

            FloatLayout:
                size_hint_y: None
                height: dp(56) if app.has_qr else 0
                opacity: 1 if app.has_qr else 0
                Button:
                    id: dl_btn
                    text: 'Saved to Gallery' if app.saved else 'Download'
                    bold: True
                    font_size: '16sp'
                    background_normal: ''
                    background_down: ''
                    background_color: 0, 0, 0, 0
                    color: (1, 1, 1, 1) if app.saved else app.fg
                    on_release: app.download(name_input.text)
                    canvas.before:
                        Color:
                            rgba: app.ok if app.saved else app.surface
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(16)]
                        Color:
                            rgba: app.ok if app.saved else app.accent
                        Line:
                            rounded_rectangle: self.x, self.y, self.width, self.height, dp(16)
                            width: dp(1.5)
                CheckAnim:
                    id: check
                    size_hint: None, None
                    size: dp(30), dp(30)
                    pos: dl_btn.center_x - dp(108), dl_btn.center_y - dp(15)
                    opacity: 1 if app.saved else 0

    Label:
        text: 'QR code maker made by sabbir'
        color: app.hint
        font_size: '12sp'
        size_hint_y: None
        height: dp(36)
"""


class MainRoot(BoxLayout):
    pass


class ThemeDialog(ModalView):
    pass


class ThemeIcon(Widget):
    """Sun (light mode) ba moon (dark mode) icon, canvas diye aanka."""

    kind = StringProperty("light")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.redraw, size=self.redraw, kind=self.redraw)

    def redraw(self, *_):
        self.canvas.clear()
        s = min(self.width, self.height)
        cx, cy = self.center
        app = App.get_running_app()
        cut = app.field if app else (1, 1, 1, 1)
        with self.canvas:
            if self.kind == "light":
                Color(1.0, 0.74, 0.16, 1)
                r = s * 0.2
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
                for i in range(8):
                    a = math.radians(i * 45)
                    x1, y1 = cx + math.cos(a) * s * 0.32, cy + math.sin(a) * s * 0.32
                    x2, y2 = cx + math.cos(a) * s * 0.45, cy + math.sin(a) * s * 0.45
                    Line(points=[x1, y1, x2, y2], width=dp(2), cap="round")
            else:
                Color(0.66, 0.62, 1.0, 1)
                r = s * 0.36
                Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
                Color(*cut)
                r2 = s * 0.3
                ox, oy = cx + s * 0.17, cy + s * 0.12
                Ellipse(pos=(ox - r2, oy - r2), size=(2 * r2, 2 * r2))
                Color(1, 1, 1, 0.9)
                st = s * 0.05
                Ellipse(pos=(cx + s * 0.22, cy - s * 0.3), size=(st * 2, st * 2))


class CheckAnim(Widget):
    """Animated right sign (circle + tick draw hoye ashe)."""

    progress = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.redraw, size=self.redraw, progress=self.redraw)

    def redraw(self, *_):
        self.canvas.clear()
        w, h = self.size
        x, y = self.pos
        p = self.progress
        with self.canvas:
            Color(1, 1, 1, 1)
            r = (w / 2) * min(p * 2.0, 1.0)
            if r > 0:
                Line(circle=(self.center_x, self.center_y, r), width=dp(2))
            t = max(0.0, (p - 0.5) * 2.0)
            if t > 0:
                a = (x + w * 0.28, y + h * 0.52)
                b = (x + w * 0.44, y + h * 0.36)
                c = (x + w * 0.74, y + h * 0.68)
                if t < 0.4:
                    k = t / 0.4
                    pts = [a[0], a[1], a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]
                else:
                    k = (t - 0.4) / 0.6
                    pts = [
                        a[0], a[1], b[0], b[1],
                        b[0] + (c[0] - b[0]) * k, b[1] + (c[1] - b[1]) * k,
                    ]
                Line(points=pts, width=dp(2.4), cap="round", joint="round")


THEMES = {
    "light": dict(
        bg=(0.955, 0.96, 0.985, 1),
        surface=(1, 1, 1, 1),
        field=(0.93, 0.94, 0.97, 1),
        fg=(0.07, 0.08, 0.13, 1),
        hint=(0.43, 0.46, 0.56, 1),
        accent=(0.42, 0.35, 0.95, 1),
        accent2=(0.26, 0.56, 1.0, 1),
        line=(0, 0, 0, 0.08),
    ),
    "dark": dict(
        bg=(0.035, 0.04, 0.07, 1),
        surface=(0.085, 0.095, 0.145, 1),
        field=(0.115, 0.13, 0.19, 1),
        fg=(0.95, 0.96, 0.99, 1),
        hint=(0.56, 0.6, 0.7, 1),
        accent=(0.55, 0.48, 1.0, 1),
        accent2=(0.3, 0.64, 1.0, 1),
        line=(1, 1, 1, 0.09),
    ),
}


def make_gradient(c1, c2):
    tex = Texture.create(size=(2, 1), colorfmt="rgba")
    vals = [int(v * 255) for v in (*c1[:3], 1, *c2[:3], 1)]
    tex.blit_buffer(bytes(vals), colorfmt="rgba", bufferfmt="ubyte")
    tex.mag_filter = "linear"
    tex.min_filter = "linear"
    tex.wrap = "clamp_to_edge"
    return tex


class QRMakerApp(App):
    title = "QR CODE MAKER BY SABBIR"
    icon = os.path.join(_HERE, "icon.png")
    logo_path = StringProperty(os.path.join(_HERE, "logo.png"))
    status = StringProperty("")
    status_color = ColorProperty((0.43, 0.46, 0.56, 1))
    has_qr = BooleanProperty(False)
    saved = BooleanProperty(False)
    mode = StringProperty("light")

    bg = ColorProperty(THEMES["light"]["bg"])
    surface = ColorProperty(THEMES["light"]["surface"])
    field = ColorProperty(THEMES["light"]["field"])
    fg = ColorProperty(THEMES["light"]["fg"])
    hint = ColorProperty(THEMES["light"]["hint"])
    accent = ColorProperty(THEMES["light"]["accent"])
    line = ColorProperty(THEMES["light"]["line"])
    ok = ColorProperty((0.13, 0.68, 0.38, 1))
    grad_tex = ObjectProperty(None, allownone=True)

    current_img = None

    # ---------- build ----------
    def build(self):
        Window.softinput_mode = "below_target"
        self.set_theme("light")
        Builder.load_string(KV)
        self.root_widget = MainRoot()
        return self.root_widget

    def on_start(self):
        if platform == "android":
            try:
                from android.permissions import Permission, request_permissions

                request_permissions([Permission.WRITE_EXTERNAL_STORAGE])
            except Exception as e:
                print("Permission error:", e)

    # ---------- theme ----------
    def set_theme(self, mode):
        self.mode = mode
        t = THEMES[mode]
        self.bg, self.surface, self.field = t["bg"], t["surface"], t["field"]
        self.fg, self.hint, self.accent, self.line = t["fg"], t["hint"], t["accent"], t["line"]
        self.grad_tex = make_gradient(t["accent"], t["accent2"])
        self.status_color = t["hint"]
        Window.clearcolor = t["bg"]

    def choose_theme(self, mode, dialog):
        self.set_theme(mode)
        Clock.schedule_once(lambda *_: dialog.dismiss(), 0.18)

    # ---------- menu ----------
    def open_menu(self, caller):
        dd = DropDown(auto_width=False, width=dp(170))
        btn = Button(
            text="Settings",
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=self.surface,
            color=self.fg,
            font_size="15sp",
        )
        btn.bind(on_release=lambda *_: (dd.dismiss(), ThemeDialog().open()))
        dd.add_widget(btn)
        dd.open(caller)

    # ---------- helpers ----------
    def _say(self, text, kind="info"):
        self.status = text
        self.status_color = {
            "info": self.hint,
            "ok": self.ok,
            "error": (0.93, 0.32, 0.34, 1),
        }[kind]

    def paste(self, field):
        try:
            field.text = (Clipboard.paste() or "").strip()
        except Exception:
            self._say("Could not paste. Long-press the box to paste.", "error")

    # ---------- GENERATE ----------
    def generate(self, link):
        link = link.strip()
        self.saved = False
        if not link:
            self._say("Please paste a link first.", "error")
            return
        try:
            maker = qr.QRCode(
                version=None,
                error_correction=qr.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            maker.add_data(link)
            maker.make(fit=True)
            img = maker.make_image(fill_color="black", back_color="white")

            self.current_img = img
            preview_path = os.path.join(self.user_data_dir, "preview.png")
            img.save(preview_path)

            preview = self.root_widget.ids.qr_preview
            preview.source = preview_path
            preview.reload()
            if preview.texture:
                preview.texture.mag_filter = "nearest"
                preview.texture.min_filter = "nearest"

            self.has_qr = True
            self._say("QR code ready. Tap Download to save it.")
        except Exception as e:
            self._say("Error: " + str(e), "error")

    # ---------- SAVE TO GALLERY ----------
    def _save_android(self, filename):
        from jnius import autoclass

        tmp = os.path.join(self.user_data_dir, "export.png")
        self.current_img.save(tmp)

        sdk = autoclass("android.os.Build$VERSION").SDK_INT
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        activity = PythonActivity.mActivity

        if sdk >= 29:
            ContentValues = autoclass("android.content.ContentValues")
            MediaStore = autoclass("android.provider.MediaStore$Images$Media")
            BitmapFactory = autoclass("android.graphics.BitmapFactory")
            CompressFormat = autoclass("android.graphics.Bitmap$CompressFormat")

            resolver = activity.getContentResolver()
            values = ContentValues()
            values.put("_display_name", filename)
            values.put("mime_type", "image/png")
            values.put("relative_path", "Pictures/QR Code Maker")
            uri = resolver.insert(MediaStore.EXTERNAL_CONTENT_URI, values)
            if uri is None:
                raise RuntimeError("Gallery access denied")
            stream = resolver.openOutputStream(uri)
            bitmap = BitmapFactory.decodeFile(tmp)
            bitmap.compress(CompressFormat.PNG, 100, stream)
            stream.close()
        else:
            from android.storage import primary_external_storage_path

            folder = os.path.join(primary_external_storage_path(), "Pictures", "QR Code Maker")
            os.makedirs(folder, exist_ok=True)
            dest = os.path.join(folder, filename)
            shutil.copy(tmp, dest)
            MediaScanner = autoclass("android.media.MediaScannerConnection")
            MediaScanner.scanFile(activity, [dest], ["image/png"], None)

    def _save_desktop(self, filename):
        folder = os.path.join(os.path.expanduser("~"), "Pictures", "QR Code Maker")
        os.makedirs(folder, exist_ok=True)
        self.current_img.save(os.path.join(folder, filename))

    def download(self, name):
        if self.current_img is None:
            self._say("Generate a QR code first.", "error")
            return
        name = name.strip() or "qrcode_" + time.strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r'[\\/:*?"<>|]+', "_", name)
        filename = safe + ".png"
        try:
            if platform == "android":
                self._save_android(filename)
            else:
                self._save_desktop(filename)

            self.saved = True
            self._say("Saved to Gallery: " + filename, "ok")

            chk = self.root_widget.ids.check
            Animation.cancel_all(chk)
            chk.progress = 0
            Animation(progress=1, d=0.8, t="out_quad").start(chk)
            Clock.schedule_once(lambda *_: setattr(self, "saved", False), 3.5)
        except Exception as e:
            self._say("Could not save: " + str(e), "error")


if __name__ == "__main__":
    QRMakerApp().run()
