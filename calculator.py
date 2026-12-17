
import customtkinter as ctk
import tkinter as tk
import ast
import math
import operator

# ---------- COLORS ----------
ctk.set_appearance_mode("light")

BG = "#E7DED1"
PANEL = "#FAF7F1"
BUTTON = "#EDE4D8"
GOLD = "#B89560"
GOLD_HOVER = "#987747"
TEXT = "#40372E"
MUTED = "#A49683"
WHITE = "#FFFEFC"

# ---------- SETTINGS ----------
angle_mode = "DEG"
last_answer = 0

# ---------- MATH FUNCTIONS ----------
def sin(x):
    return math.sin(math.radians(x) if angle_mode == "DEG" else x)

def cos(x):
    return math.cos(math.radians(x) if angle_mode == "DEG" else x)

def tan(x):
    return math.tan(math.radians(x) if angle_mode == "DEG" else x)

def factorial(x):
    if not isinstance(x, (int, float)) or x < 0 or not float(x).is_integer():
        raise ValueError("Factorial requires a nonnegative integer")
    if x > 170:
        raise ValueError("Number too large")
    return math.factorial(int(x))

FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": sin,
    "cos": cos,
    "tan": tan,
    "log": math.log10,
    "ln": math.log,
    "fact": factorial,
    "abs": abs,
    "exp": math.exp,
}

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

def evaluate(node):
    if isinstance(node, ast.Expression):
        return evaluate(node.body)

    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value

    if isinstance(node, ast.Name):
        constants = {
            "pi": math.pi,
            "e": math.e,
            "ans": last_answer,
        }
        if node.id in constants:
            return constants[node.id]
        raise ValueError("Unknown constant")

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = evaluate(node.left)
        right = evaluate(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent too large")

        result = OPERATORS[type(node.op)](left, right)

        if not math.isfinite(result) or abs(result) > 1e100:
            raise ValueError("Result too large")

        return result

    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
        return UNARY[type(node.op)](evaluate(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function")

        name = node.func.id

        if name not in FUNCTIONS or node.keywords or len(node.args) != 1:
            raise ValueError("Invalid function")

        return FUNCTIONS[name](evaluate(node.args[0]))

    raise ValueError("Invalid expression")


def safe_calculate(expression):
    tree = ast.parse(expression, mode="eval")
    result = evaluate(tree)

    if not isinstance(result, (int, float)) or not math.isfinite(result):
        raise ValueError("Invalid result")

    return result


# ---------- MAIN WINDOW ----------
app = ctk.CTk()
app.title("LUXE SCIENTIFIC")
app.geometry("560x820")
app.resizable(False, False)
app.configure(fg_color=BG)

expression = tk.StringVar()
history = tk.StringVar(value="SCIENTIFIC CALCULATOR")
mode_label = tk.StringVar(value="DEG")


# ---------- CALCULATOR FUNCTIONS ----------
def press(value):
    current = expression.get()

    if value == "AC":
        expression.set("")
        history.set("SCIENTIFIC CALCULATOR")

    elif value == "DEL":
        expression.set(current[:-1])

    elif value == "=":
        calculate()

    elif value == "DEG/RAD":
        global angle_mode
        angle_mode = "RAD" if angle_mode == "DEG" else "DEG"
        mode_label.set(angle_mode)

    else:
        expression.set(current + value)


def calculate():
    global last_answer

    current = expression.get()

    if not current:
        return

    try:
        math_expression = (
            current.replace("×", "*")
            .replace("÷", "/")
            .replace("^", "**")
            .replace("π", "pi")
        )

        result = safe_calculate(math_expression)
        last_answer = result

        if isinstance(result, float):
            result = round(result, 10)

        history.set(current + " =")
        expression.set(str(result))

    except ZeroDivisionError:
        history.set("Cannot divide by zero")
        expression.set("")

    except Exception:
        history.set("Invalid calculation")
        expression.set("")


def keyboard(event):
    key = event.char

    if key in "0123456789.+-*/()%":
        expression.set(expression.get() + key)

    elif event.keysym == "Return":
        calculate()

    elif event.keysym == "BackSpace":
        expression.set(expression.get()[:-1])

    elif event.keysym == "Escape":
        expression.set("")
        history.set("SCIENTIFIC CALCULATOR")


app.bind("<Key>", keyboard)


# ---------- HEADER ----------
header = ctk.CTkFrame(app, fg_color="transparent")
header.pack(fill="x", padx=25, pady=(20, 10))

ctk.CTkLabel(
    header,
    text="LUXE",
    font=("Helvetica", 27, "bold"),
    text_color=GOLD
).pack(anchor="w")

ctk.CTkLabel(
    header,
    text="SCIENTIFIC COLLECTION  /  NO. 02",
    font=("Helvetica", 10),
    text_color=MUTED
).pack(anchor="w")


# ---------- DISPLAY ----------
display_card = ctk.CTkFrame(
    app,
    fg_color=PANEL,
    corner_radius=25,
    border_width=1,
    border_color=WHITE
)
display_card.pack(fill="x", padx=20, pady=15)

ctk.CTkLabel(
    display_card,
    text="DISPLAY",
    font=("Helvetica", 10, "bold"),
    text_color=GOLD
).pack(anchor="w", padx=20, pady=(15, 5))

ctk.CTkLabel(
    display_card,
    textvariable=history,
    font=("Helvetica", 11),
    text_color=MUTED
).pack(anchor="e", padx=20)

ctk.CTkEntry(
    display_card,
    textvariable=expression,
    font=("Helvetica", 28),
    text_color=TEXT,
    fg_color="transparent",
    border_width=0,
    justify="right",
    height=65
).pack(fill="x", padx=15, pady=(0, 12))


# ---------- SCIENTIFIC BUTTONS ----------
button_panel = ctk.CTkFrame(
    app,
    fg_color=PANEL,
    corner_radius=25,
    border_width=1,
    border_color=WHITE
)
button_panel.pack(fill="both", expand=True, padx=24, pady=(5, 20))

buttons = [
    ["sin(", "cos(", "tan(", "sqrt(", "DEG/RAD"],
    ["AC", "DEL", "(", ")", "÷"],
    ["7", "8", "9", "×", "log("],
    ["4", "5", "6", "-", "ln("],
    ["1", "2", "3", "+", "π"],
    ["0", ".", "^", "%", "e"],
    ["fact(", "abs(", "exp(", "ans", "="],
]

for row_index, row in enumerate(buttons):
    for col_index, value in enumerate(row):

        if value == "=":
            color = GOLD
            text_color = WHITE
            hover = GOLD_HOVER

        elif value == "AC":
            color = "#E9DCD1"
            text_color = "#9C695B"
            hover = BUTTON

        elif value in ["DEG/RAD", "DEL"]:
            color = "#E5D9C9"
            text_color = GOLD
            hover = BUTTON

        elif value in ["sin(", "cos(", "tan(", "sqrt(", "log(", "ln(", "π", "e", "fact(", "abs(", "exp(", "ans"]:
            color = "#EAE0D2"
            text_color = GOLD
            hover = BUTTON

        else:
            color = WHITE
            text_color = TEXT
            hover = BUTTON
        button = ctk.CTkButton(
            button_panel,
            text=value,
            font=("Helvetica", 10 if value == "DEG/RAD" else 13, "bold"),
            fg_color=color,
            text_color=text_color,
            hover_color=hover,
            corner_radius=13,
            height=48,
            command=lambda v=value: press(v)
        )
        button.grid(
            row=row_index,
            column=col_index,
            padx=9,
            pady=8,
            sticky="nsew"
        )

for col in range(5):
    button_panel.grid_columnconfigure(col, weight=1)

for row in range(7):
    button_panel.grid_rowconfigure(row, weight=1)


# ---------- FOOTER ----------
ctk.CTkLabel(
    app,
    textvariable=mode_label,
    font=("Helvetica", 10, "bold"),
    text_color=GOLD
).pack(pady=(0, 10))

app.mainloop()
