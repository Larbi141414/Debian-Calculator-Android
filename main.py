# -*- coding: utf-8 -*-
"""Debian Calculator Android - Kivy port. MIT License."""
import ast
import math
import operator

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.utils import get_color_from_hex

BG = get_color_from_hex("#101827")
PANEL = get_color_from_hex("#172337")
DISPLAY = get_color_from_hex("#0b1220")
TEXT = get_color_from_hex("#edf4ff")
MUTED = get_color_from_hex("#9fb0c8")
BLUE = get_color_from_hex("#38bdf8")


class SafeMath:
    BIN = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow,
    }
    UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def __init__(self, degrees=True):
        self.degrees = degrees
        self.constants = {"pi": math.pi, "e": math.e}
        self.functions = {
            "sqrt": math.sqrt, "abs": abs, "round": round,
            "floor": math.floor, "ceil": math.ceil, "exp": math.exp,
            "ln": math.log, "log": math.log10,
        }

    def call(self, name, args):
        if name in ("sin", "cos", "tan"):
            x = math.radians(args[0]) if self.degrees else args[0]
            return getattr(math, name)(x)
        if name in ("asin", "acos", "atan"):
            x = getattr(math, name)(args[0])
            return math.degrees(x) if self.degrees else x
        if name == "fact":
            n = args[0]
            if int(n) != n or n < 0 or n > 170:
                raise ValueError("fact() accepts integers from 0 to 170")
            return math.factorial(int(n))
        if name not in self.functions:
            raise ValueError("Unknown function: " + name)
        return self.functions[name](*args)

    def visit(self, node):
        if isinstance(node, ast.Expression):
            return self.visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self.BIN:
            left, right = self.visit(node.left), self.visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent is too large")
            return self.BIN[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.UNARY:
            return self.UNARY[type(node.op)](self.visit(node.operand))
        if isinstance(node, ast.Name) and node.id in self.constants:
            return self.constants[node.id]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.keywords:
                raise ValueError("Keyword arguments are not supported")
            return self.call(node.func.id, [self.visit(x) for x in node.args])
        raise ValueError("Unsupported expression")

    def calculate(self, expression):
        expression = expression.replace("^", "**").replace("×", "*").replace("÷", "/")
        result = self.visit(ast.parse(expression, mode="eval"))
        if isinstance(result, complex) or (
            isinstance(result, float) and not math.isfinite(result)
        ):
            raise ValueError("Result is not finite")
        return result


class CalculatorRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(12), spacing=dp(8),
                         **kwargs)
        self.degrees = True
        self.last_result = None
        self.history = []
        self.expression = TextInput(
            text="", multiline=False, halign="right", font_size="27sp",
            foreground_color=TEXT, cursor_color=BLUE,
            background_color=DISPLAY, hint_text="اكتب العملية الحسابية",
            hint_text_color=MUTED, size_hint_y=None, height=dp(82),
            padding=[dp(12), dp(20), dp(12), dp(10)]
        )
        self.add_widget(Label(
            text="[b]DEBIAN CALCULATOR[/b]     آلة حاسبة علمية",
            markup=True, color=TEXT, font_size="18sp",
            size_hint_y=None, height=dp(42)
        ))
        self.add_widget(self.expression)

        self.result = Label(text="جاهز", color=BLUE, font_size="18sp",
                            halign="right", valign="middle",
                            size_hint_y=None, height=dp(38))
        self.result.bind(size=lambda obj, val: setattr(obj, "text_size", val))
        self.add_widget(self.result)

        toolbar = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(7))
        self.mode_button = self.make_button("DEG", "#17415a", BLUE,
                                            self.toggle_mode)
        toolbar.add_widget(self.mode_button)
        toolbar.add_widget(self.make_button("السجل", "#24344c", TEXT,
                                            self.show_history))
        toolbar.add_widget(self.make_button("نسخ", "#24344c", TEXT,
                                            self.copy_result))
        self.add_widget(toolbar)

        grid = GridLayout(cols=5, spacing=dp(6), padding=[0, dp(2)],
                          size_hint_y=1)
        rows = [
            ["sin", "cos", "tan", "√", "("],
            ["asin", "acos", "atan", "x²", ")"],
            ["7", "8", "9", "÷", "⌫"],
            ["4", "5", "6", "×", "C"],
            ["1", "2", "3", "−", "%"],
            ["0", ".", "π", "+", "="],
            ["ln", "log", "fact", "e", "^"],
        ]
        for row in rows:
            for label in row:
                if label == "=":
                    callback = self.calculate
                elif label == "C":
                    callback = self.clear
                elif label == "⌫":
                    callback = self.backspace
                else:
                    callback = lambda value=label: self.press(value)
                if label == "=":
                    color, fg = "#38bdf8", "#071522"
                elif label in ("C", "⌫"):
                    color, fg = "#572c3a", "#ffb0bd"
                elif label in ("+", "−", "×", "÷", "%", "^", "(", ")"):
                    color, fg = "#203d59", BLUE
                elif label.isalpha() or label in ("√", "π", "x²"):
                    color, fg = "#1b2b42", "#b9d7f5"
                else:
                    color, fg = "#172337", TEXT
                grid.add_widget(self.make_button(label, color, fg, callback))
        self.add_widget(grid)

        self.add_widget(Label(
            text="Python • Kivy • MIT License",
            color=MUTED, font_size="11sp",
            size_hint_y=None, height=dp(22)
        ))

    def make_button(self, title, bg, fg, callback):
        button = Button(
            text=title, background_normal="", background_down="",
            background_color=get_color_from_hex(bg), color=fg,
            font_size="16sp", bold=True
        )
        button.bind(on_release=lambda *_: callback())
        return button

    def press(self, value):
        mapping = {
            "−": "-", "×": "*", "÷": "/", "√": "sqrt(",
            "π": "pi", "x²": "**2"
        }
        value = mapping.get(value, value)
        if value in ("sin", "cos", "tan", "asin", "acos", "atan",
                     "ln", "log", "fact"):
            value += "("
        self.expression.text += value
        self.expression.focus = True
        self.expression.cursor = (len(self.expression.text), 0)

    def clear(self):
        self.expression.text = ""
        self.result.text = "جاهز"

    def backspace(self):
        self.expression.text = self.expression.text[:-1]

    def calculate(self):
        expr = self.expression.text.strip()
        if not expr:
            return
        try:
            value = SafeMath(self.degrees).calculate(expr)
            shown = f"{value:.12g}" if isinstance(value, float) else str(value)
            self.result.text = "= " + shown
            self.last_result = shown
            self.history.insert(0, (expr, shown))
            self.history = self.history[:100]
        except ZeroDivisionError:
            self.result.text = "خطأ: القسمة على صفر"
        except (ValueError, SyntaxError, TypeError, OverflowError) as exc:
            self.result.text = "خطأ: " + str(exc)

    def toggle_mode(self):
        self.degrees = not self.degrees
        self.mode_button.text = "DEG" if self.degrees else "RAD"
        self.result.text = "وضع الدرجات" if self.degrees else "وضع الراديان"

    def copy_result(self):
        if self.last_result is not None:
            Clipboard.copy(self.last_result)
            self.result.text = "تم نسخ النتيجة"

    def show_history(self):
        content = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        scroll = ScrollView()
        listing = GridLayout(cols=1, spacing=dp(5), size_hint_y=None)
        listing.bind(minimum_height=listing.setter("height"))
        for expr, result in self.history:
            item = Button(text=f"{expr}  =  {result}", size_hint_y=None,
                          height=dp(48), background_normal="",
                          background_color=PANEL, color=TEXT)
            item.bind(on_release=lambda btn, e=expr: self.use_history(e))
            listing.add_widget(item)
        scroll.add_widget(listing)
        content.add_widget(scroll)
        close = Button(text="إغلاق", size_hint_y=None, height=dp(45),
                       background_normal="", background_color=BLUE,
                       color=DISPLAY)
        content.add_widget(close)
        popup = Popup(title="سجل العمليات", content=content,
                      size_hint=(0.92, 0.8))
        close.bind(on_release=popup.dismiss)
        popup.open()

    def use_history(self, expr):
        self.expression.text = expr


class DebianCalculatorApp(App):
    title = "Debian Calculator"

    def build(self):
        return CalculatorRoot()


if __name__ == "__main__":
    DebianCalculatorApp().run()
