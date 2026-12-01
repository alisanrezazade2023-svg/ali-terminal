
import arabic_reshaper
from bidi.algorithm import get_display

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.metrics import dp

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView


font = "/system/fonts/SECNaskhArabic-Regular.ttf"
LabelBase.register(name="Persian", fn_regular=font)


def fa(text):
    return get_display(arabic_reshaper.reshape(str(text)))


GREEN = (0, 1, 0.5, 1)
DARK = (0.015, 0.045, 0.03, 1)
WHITE = (1, 1, 1, 1)
RED = (0.75, 0.02, 0.02, 1)

Window.clearcolor = DARK


class AliTerminal(App):

    def build(self):
        self.title = "پایانه علی"
        self.speed = 0.2
        self.running = False
        self.scan_event = None
        self.output_lines = []

        self.lines = [
            "010010101001010",
            "000000000000000000",
            "111111000011110000",
            "101010101010101010",
            "000011110000111100",
            "110011001100110011",
            "101101101101101101",
        ]

        self.index = 0

        self.root_box = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(12)
        )

        self.show_home()
        return self.root_box

    def make_button(self, text, callback):

        btn = Button(
            text=fa(text),
            font_name="Persian",
            font_size="17sp",
            color=WHITE,
            background_normal="",
            background_color=RED,
            size_hint_y=None,
            height=dp(52)
        )

        btn.bind(on_press=callback)
        return btn

    def make_title(self, text):

        return Label(
            text=fa(text),
            font_name="Persian",
            font_size="25sp",
            bold=True,
            color=GREEN,
            size_hint_y=None,
            height=dp(60)
        )

    def show_home(self):

        self.root_box.clear_widgets()

        self.root_box.add_widget(
            self.make_title("پایانه علی")
        )

        self.number = TextInput(
            hint_text=fa("شماره را وارد کنید"),
            font_name="Persian",
            font_size="20sp",
            halign="center",
            multiline=False,
            input_filter="int",
            background_color=(0.02, 0.10, 0.06, 1),
            foreground_color=GREEN,
            cursor_color=GREEN,
            size_hint_y=None,
            height=dp(65)
        )

        self.number.bind(
            on_text_validate=self.start_scan
        )

        self.root_box.add_widget(self.number)

        self.root_box.add_widget(
            self.make_button(
                "شروع ویروس ریزی",
                self.start_scan
            )
        )

        self.root_box.add_widget(
            self.make_button(
                "توقف ویروس ریزی",
                self.stop_scan
            )
        )

        buttons = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(52)
        )

        buttons.add_widget(
            self.make_button(
                "تنظیمات",
                self.show_settings
            )
        )

        buttons.add_widget(
            self.make_button(
                "درباره برنامه",
                self.show_about
            )
        )

        self.root_box.add_widget(buttons)

        self.output_content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(5)
        )

        self.output_content.bind(
            minimum_height=self.output_content.setter("height")
        )

        self.scroll = ScrollView()
        self.scroll.add_widget(self.output_content)

        self.root_box.add_widget(self.scroll)

        self.render_output()

    def add_line(self, text):

        if not str(text).isdigit():
            return

        self.output_lines.append(str(text))
        self.output_lines = self.output_lines[-100:]

        self.render_output()

    def render_output(self):

        if not hasattr(self, "output_content"):
            return

        self.output_content.clear_widgets()

        for line in self.output_lines:

            label = Label(
                text=line,
                font_name="Roboto",
                color=GREEN,
                font_size="16sp",
                halign="left",
                valign="middle",
                size_hint_y=None
            )

            label.bind(
                width=lambda obj, value:
                setattr(obj, "text_size", (value, None))
            )

            label.bind(
                texture_size=lambda obj, value:
                setattr(obj, "height", value[1] + dp(8))
            )

            self.output_content.add_widget(label)

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0
        )

    def start_scan(self, instance=None):

        if self.running:
            return

        number = self.number.text.strip()

        if not number.isdigit():
            return

        self.running = True
        self.output_lines = []
        self.index = 0

        self.scan_event = Clock.schedule_interval(
            self.write_output,
            self.speed
        )

    def write_output(self, dt):

        if not self.running:
            return False

        if self.index >= len(self.lines):
            self.index = 0

        self.add_line(self.lines[self.index])
        self.index += 1

    def stop_scan(self, instance=None):

        self.running = False

        if self.scan_event is not None:
            self.scan_event.cancel()
            self.scan_event = None

    def show_settings(self, instance):

        self.stop_scan()
        self.root_box.clear_widgets()

        self.root_box.add_widget(
            self.make_title("تنظیمات")
        )

        self.speed_label = Label(
            text=fa("سرعت: ") + str(self.speed),
            font_name="Persian",
            color=GREEN,
            size_hint_y=None,
            height=dp(55)
        )

        self.root_box.add_widget(self.speed_label)

        self.root_box.add_widget(
            self.make_button(
                "تغییر سرعت",
                self.change_speed
            )
        )

        self.root_box.add_widget(
            self.make_button(
                "پاک کردن خروجی",
                self.clear_output
            )
        )

        self.root_box.add_widget(
            self.make_button(
                "بازگشت",
                self.back_home
            )
        )

    def change_speed(self, instance):

        speeds = [0.2, 0.5, 1.0]
        current = speeds.index(self.speed)

        self.speed = speeds[
            (current + 1) % len(speeds)
        ]

        self.speed_label.text = (
            fa("سرعت: ") + str(self.speed)
        )

    def clear_output(self, instance):

        self.stop_scan()
        self.output_lines = []
        self.back_home()

    def show_about(self, instance):

        self.stop_scan()
        self.root_box.clear_widgets()

        self.root_box.add_widget(
            self.make_title("درباره برنامه")
        )

        info = Label(
            text=fa(
                "پایانه علی\n\n"
                "نسخه: ۱.۹\n\n"
                "زبان برنامه‌نویسی: پایتون\n\n"
                "سازنده: علی\n\n"
            ),
            font_name="Persian",
            color=GREEN,
            font_size="16sp"
        )

        self.root_box.add_widget(info)

        self.root_box.add_widget(
            self.make_button(
                "بازگشت",
                self.back_home
            )
        )

    def back_home(self, instance=None):

        self.stop_scan()
        self.show_home()


if __name__ == "__main__":
    AliTerminal().run()
