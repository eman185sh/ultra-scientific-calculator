import tkinter as tk
from tkinter import messagebox
import math
import json
from datetime import datetime
import os
import re

HISTORY_FILE = "calculator_history.json"

root = tk.Tk()
root.title("Ultra Advanced Scientific Calculator 🚀")
root.geometry("450x650")
root.configure(bg="#1c1c1c")

clear_on_next = False
memory_value = 0.0

expression_display = tk.Label(root, text="", anchor='e', font=("Arial", 16), bg="#fdfdfd", fg="#6c757d", padx=10)
expression_display.grid(row=0, column=0, columnspan=6, pady=(10, 0), padx=15, sticky="nsew")

entry = tk.Entry(root, width=30, font=("Arial", 30), borderwidth=0, relief="flat", justify="right", bg="#fdfdfd", fg="#1c1c1c")
entry.grid(row=1, column=0, columnspan=6, pady=(0, 10), padx=15, sticky="nsew")

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_history(history_list):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history_list, f, indent=4)

def add_to_history(expression, result):
    history = load_history()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry_to_save = {"timestamp": timestamp,"expression": expression,"result": result}
    history.insert(0, entry_to_save)
    save_history(history)

def open_history_window():
    history_win = tk.Toplevel(root)
    history_win.title("Calculation History 📜")
    history_win.geometry("400x500")
    history_win.configure(bg="#2e2e2e")
    search_label = tk.Label(history_win, text="Search (Date, Expression or Result):", font=("Arial", 12), bg="#2e2e2e", fg="white")
    search_label.pack(pady=5)
    search_entry = tk.Entry(history_win, width=25, font=("Arial", 12), borderwidth=2)
    search_entry.pack(pady=5)
    history_display = tk.Text(history_win, width=50, height=20, font=("Courier New", 10), bg="#1c1c1c", fg="#fdfdfd", padx=5, pady=5)
    history_display.pack(pady=5, padx=5, fill="both", expand=True)
    def display_history(search_term=""):
        history_display.delete('1.0', tk.END)
        history = load_history()
        if not history:
            history_display.insert(tk.END, "No history records found.")
            return
        filtered_history = []
        if search_term:
            search_term = search_term.lower()
            for item in history:
                if search_term in item['timestamp'].lower() or search_term in item['expression'].lower() or search_term in item['result'].lower():
                    filtered_history.append(item)
        else:
            filtered_history = history
        if filtered_history:
            for item in filtered_history:
                display_text = f"[{item['timestamp']}]\nInput: {item['expression']}\nResult: {item['result']}\n{'-'*50}\n"
                history_display.insert(tk.END, display_text)
        else:
            history_display.insert(tk.END, f"No entries found matching '{search_term}'.")
    def on_search_change(*args):
        display_history(search_entry.get())
    search_entry.bind('<KeyRelease>', on_search_change)
    display_history()
    history_win.mainloop()

def memory_clear():
    global memory_value
    memory_value = 0.0
    messagebox.showinfo("Memory", "Memory cleared (M=0).")

def memory_recall():
    global clear_on_next
    clear_on_next = False
    clear()
    entry.insert(tk.END, str(memory_value))
    expression_display.config(text=str(memory_value))

def _safe_eval(expr):
    # قائمة بأسماء الدوال التي يجب وضع علامة '*' قبلها إذا سبقها رقم أو قوس مغلق
    funcs_list = r'(sin|cos|tan|sinh|cosh|tanh|log|log10|sqrt|exp|deg|rad|Root|pi|e)'

    # 1. Replace function names followed by a number with function(number)
    expr = re.sub(r'(\b' + funcs_list + r')(\d+)', r'\1(\2)', expr)
    
    # 2. Implicit multiplication: Number or ')' immediately followed by a function, 'pi', 'e' or '('
    # A. Digit/Decimal followed by a function/constant (e.g., 213sin, 5pi)
    expr = re.sub(r'(\d|\.)\s*(\b' + funcs_list + r')', r'\1*\2', expr)
    # B. Digit/Decimal followed by an opening parenthesis (e.g., 5(2+3))
    expr = re.sub(r'(\d|\.)\s*(\()', r'\1*\2', expr)
    # C. Closing parenthesis followed by a Digit/Decimal (e.g., (2+3)4)
    expr = re.sub(r'(\))\s*(\d|\.)', r'\1*\2', expr)
    # D. Closing parenthesis followed by a function/constant (e.g., (2+3)sin(4))
    expr = re.sub(r'(\))\s*(\b' + funcs_list + r')', r'\1*\2', expr)
    # E. Closing parenthesis followed by an opening parenthesis (e.g., (2+3)(4-1))
    expr = re.sub(r'(\))\s*(\()', r'\1*\2', expr)
    
    # Replace Root with sqrt to handle the Root button before evaluation
    expr = expr.replace("Root", "sqrt")

    expr = expr.replace("^", "**")
    
    allowed = {
        "pi": math.pi,
        "e": math.e,
        "sin": lambda x: math.sin(math.radians(x)),
        "cos": lambda x: math.cos(math.radians(x)),
        "tan": lambda x: math.tan(math.radians(x)),
        "sinh": lambda x: math.sinh(math.radians(x)),
        "cosh": lambda x: math.cosh(math.radians(x)),
        "tanh": lambda x: math.tanh(math.radians(x)),
        "sqrt": math.sqrt,
        "log": math.log,
        "log10": math.log10,
        "exp": math.exp,
        "deg": lambda x: math.degrees(x),
        "rad": lambda x: math.radians(x),
    }
    return eval(expr, {"__builtins__": None}, allowed)

def memory_add():
    global memory_value
    try:
        current_value = _safe_eval(entry.get())
        memory_value += float(current_value)
        messagebox.showinfo("Memory", f"Added to memory. M={memory_value:.4f}")
    except Exception:
        messagebox.showerror("Error", "Invalid expression for memory addition.")

def memory_subtract():
    global memory_value
    try:
        current_value = _safe_eval(entry.get())
        memory_value -= float(current_value)
        messagebox.showinfo("Memory", f"Subtracted from memory. M={memory_value:.4f}")
    except Exception:
        messagebox.showerror("Error", "Invalid expression for memory subtraction.")

def start_new_or_continue(value):
    global clear_on_next
    is_operator = value in ["+", "-", "*", "/", "^", "%"]
    is_function = value.endswith("(")
    if clear_on_next:
        if not is_operator and not is_function:
            clear()
        clear_on_next = False
    entry.insert(tk.END, value)
    expression_display.config(text=expression_display.cget("text") + value)

def clear():
    global clear_on_next
    entry.delete(0, tk.END)
    expression_display.config(text="")
    clear_on_next = False

def backspace():
    global clear_on_next
    if clear_on_next:
        clear()
    else:
        current = entry.get()
        if current:
            entry.delete(len(current) - 1, tk.END)
            current_expr = expression_display.cget("text")
            expression_display.config(text=current_expr[:-1])

def toggle_sign():
    global clear_on_next
    current_text = entry.get()
    if clear_on_next:
        return
    if current_text and current_text[0] == '-':
        entry.delete(0)
    else:
        entry.insert(0, '-')

def calculate():
    global clear_on_next
    expr = entry.get()
    full_expr_history = expression_display.cget("text")
    if not expr:
        return
    try:
        result = _safe_eval(expr)
        if isinstance(result, (float, int)):
            result_str = f"{result:.10f}".rstrip('0').rstrip('.')
        else:
            result_str = str(result)
        add_to_history(full_expr_history, result_str)
        clear()
        entry.insert(tk.END, result_str)
        expression_display.config(text=f"{full_expr_history} = {result_str}")
        clear_on_next = True
    except Exception:
        clear()
        entry.insert(tk.END, "Error")
        expression_display.config(text=full_expr_history)
        clear_on_next = True

def keyboard_input(event):
    key = event.keysym
    text = event.char
    
    if text in '0123456789.+-*/%()^':
        start_new_or_continue(text)
        return 'break'
    elif key in ['Return', 'equal']:
        calculate()
        return 'break'
    elif key in ['BackSpace', 'Delete']:
        backspace()
        return 'break'
    elif text.lower() == 'c':
        clear()
        return 'break'
    elif text.lower() == 'm':
        memory_recall()
        return 'break'
    
    if len(text) == 1 and text.isprintable():
        return 'break'

root.bind('<Key>', keyboard_input)

def create_button(text, row, col, color="#424242", fg_color="white", colspan=1, command=None):
    if command is None and text not in ["C", "DEL", "+/-", "=", "Hist"]:
        command = lambda t=text: start_new_or_continue(t)
    tk.Button(root, text=text, width=5, height=1, bg=color, fg=fg_color, activebackground="#666666", activeforeground="white",
              font=("Arial", 14, "bold"), relief="raised", command=command).grid(row=row, column=col, columnspan=colspan, padx=4, pady=4, sticky="nsew")

control_row = 2
create_button("MC", control_row, 0, color="#f0ad4e", command=memory_clear)
create_button("MR", control_row, 1, color="#f0ad4e", command=memory_recall)
create_button("M+", control_row, 2, color="#f0ad4e", command=memory_add)
create_button("M-", control_row, 3, color="#f0ad4e", command=memory_subtract)
create_button("Hist", control_row, 4, color="#5cb85c", fg_color="black", command=open_history_window)
create_button("+/-", control_row, 5, color="#f0ad4e", command=toggle_sign)

control_row = 3
create_button("C", control_row, 0, color="#d9534f", command=clear)
create_button("DEL", control_row, 1, color="#d9534f", command=backspace)
create_button("(", control_row, 2, color="#6c757d")
create_button(")", control_row, 3, color="#6c757d")
create_button("Root", control_row, 4, color="#ff9500", command=lambda: start_new_or_continue('Root('))
create_button("^", control_row, 5, color="#007bff")

numbers_and_ops = [("7", 4, 0), ("8", 4, 1), ("9", 4, 2), ("/", 4, 3), ("4", 5, 0), ("5", 5, 1), ("6", 5, 2), ("*", 5, 3), ("1", 6, 0), ("2", 6, 1), ("3", 6, 2), ("-", 6, 3), ("0", 7, 0), (".", 7, 1), ("%", 7, 2), ("+", 7, 3)]
for (text, row, col) in numbers_and_ops:
    color = "#3a3a3a" if text.isdigit() or text in [".", "%"] else "#007bff"
    create_button(text, row, col, color=color)

funcs = [("sin", 4, 4), ("cos", 4, 5), ("tan", 5, 4), ("log", 5, 5), ("log10", 6, 4), ("sqrt", 6, 5), ("pi", 7, 4), ("e", 7, 5), ("sinh", 8, 0), ("cosh", 8, 1), ("tanh", 8, 2), ("exp", 8, 3)]
for (text, row, col) in funcs:
    if text in ["sin","cos","tan","sinh","cosh","tanh","log","log10","sqrt","exp"]:
        create_button(text, row, col, color="#5bc0de", command=lambda t=text+"(": start_new_or_continue(t))
    else:
        create_button(text, row, col, color="#5bc0de")

create_button("deg", 8, 4, color="#5bc0de", command=lambda: start_new_or_continue("deg("))
create_button("rad", 8, 5, color="#5bc0de", command=lambda: start_new_or_continue("rad("))
create_button("=", 9, 0, color="#5cb85c", colspan=6, command=calculate)

for i in range(10):
    root.grid_rowconfigure(i, weight=1)
for j in range(6):
    root.grid_columnconfigure(j, weight=1)

root.mainloop()