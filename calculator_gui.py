import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import math
import re
import json
import os
from datetime import datetime

class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("智能计算器")
        self.root.geometry("400x500")
        self.root.resizable(True, True)
        
        # 状态变量
        self.is_topmost = tk.BooleanVar(value=False)
        self.is_mini_mode = tk.BooleanVar(value=False)
        self.clipboard_enabled = tk.BooleanVar(value=True)
        self.auto_copy_result = tk.BooleanVar(value=True)
        
        # 计算历史
        self.history_file = os.path.join(os.path.dirname(__file__), 'calculator_history.json')
        self.history = self.load_history()
        self.last_clipboard_content = None
        
        # 正常模式尺寸
        self.normal_size = (400, 500)
        self.mini_size = (300, 100)
        
        # 创建UI
        self.create_menu()
        self.create_widgets()
        
        # 启动剪贴板监控
        if self.clipboard_enabled.get():
            self.monitor_clipboard()
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="清除历史", command=self.clear_history)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="视图", menu=view_menu)
        view_menu.add_checkbutton(label="窗口置顶", variable=self.is_topmost, 
                                   command=self.toggle_topmost)
        view_menu.add_checkbutton(label="迷你模式", variable=self.is_mini_mode,
                                   command=self.toggle_mini_mode)
        
        # 设置菜单
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="设置", menu=settings_menu)
        settings_menu.add_checkbutton(label="剪贴板自动粘贴", variable=self.clipboard_enabled,
                                       command=self.toggle_clipboard_monitor)
        settings_menu.add_checkbutton(label="自动复制结果", variable=self.auto_copy_result)
        
        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="显示历史", command=self.show_history_window)
        tools_menu.add_command(label="自然语言计算", command=self.show_nlp_window)
        tools_menu.add_command(label="批量计算", command=self.show_batch_calc_window)
    
    def create_widgets(self):
        # 主容器
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 输入框
        entry_frame = ttk.Frame(self.main_frame)
        entry_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.entry_text = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.entry_text, 
                                font=("Arial", 20), justify="right")
        self.entry.pack(fill=tk.X, ipady=10)
        
        # 按钮框架
        buttons_frame = ttk.Frame(self.main_frame)
        buttons_frame.pack(fill=tk.BOTH, expand=True)
        
        # 配置网格权重
        for i in range(7):
            buttons_frame.rowconfigure(i, weight=1)
        for j in range(5):
            buttons_frame.columnconfigure(j, weight=1)
        
        # 按钮定义
        buttons = [
            ('C', 0, 0, 2, self.clear),
            ('⌫', 0, 2, 1, self.backspace),
            ('÷', 0, 3, 1, lambda: self.press('/')),
            ('±', 0, 4, 1, self.toggle_sign),
            
            ('7', 1, 0, 1, lambda: self.press('7')),
            ('8', 1, 1, 1, lambda: self.press('8')),
            ('9', 1, 2, 1, lambda: self.press('9')),
            ('×', 1, 3, 1, lambda: self.press('*')),
            ('^', 1, 4, 1, lambda: self.press('**')),
            
            ('4', 2, 0, 1, lambda: self.press('4')),
            ('5', 2, 1, 1, lambda: self.press('5')),
            ('6', 2, 2, 1, lambda: self.press('6')),
            ('-', 2, 3, 1, lambda: self.press('-')),
            ('√', 2, 4, 1, lambda: self.press('√')),
            
            ('1', 3, 0, 1, lambda: self.press('1')),
            ('2', 3, 1, 1, lambda: self.press('2')),
            ('3', 3, 2, 1, lambda: self.press('3')),
            ('+', 3, 3, 1, lambda: self.press('+')),
            ('∛', 3, 4, 1, lambda: self.press('∛')),
            
            ('0', 4, 0, 1, lambda: self.press('0')),
            ('.', 4, 1, 1, lambda: self.press('.')),
            ('%', 4, 2, 1, lambda: self.press('%')),
            ('=', 4, 3, 2, self.calculate),
            
            ('(', 5, 0, 1, lambda: self.press('(')),
            (')', 5, 1, 1, lambda: self.press(')')),
            ('sin', 5, 2, 1, lambda: self.press('sin(')),
            ('cos', 5, 3, 1, lambda: self.press('cos(')),
            ('tan', 5, 4, 1, lambda: self.press('tan(')),
        ]
        
        # 创建按钮
        for text, row, col, colspan, cmd in buttons:
            btn = ttk.Button(buttons_frame, text=text, command=cmd)
            btn.grid(row=row, column=col, columnspan=colspan, padx=3, pady=3, sticky="nsew")
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.main_frame, textvariable=self.status_var, 
                                relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
        # 保存迷你模式和正常模式的小部件引用
        self.normal_widgets = [self.main_frame]
    
    def press(self, key):
        current = self.entry_text.get()
        self.entry_text.set(current + str(key))
        self.status_var.set(f"输入: {key}")
    
    def clear(self):
        self.entry_text.set("")
        self.status_var.set("已清除")
    
    def backspace(self):
        current = self.entry_text.get()
        if current:
            self.entry_text.set(current[:-1])
    
    def toggle_sign(self):
        current = self.entry_text.get()
        if current:
            try:
                val = float(current)
                self.entry_text.set(str(-val))
            except:
                pass
    
    def sqrt(self, x):
        return x ** 0.5
    
    def croot(self, x):
        return x ** (1/3)
    
    def calculate(self):
        try:
            expression = self.entry_text.get()
            if not expression:
                return
            
            original_expression = expression
            
            # 处理特殊运算符
            expression = re.sub(r"√(\d+(\.\d+)?)", r"self.sqrt(\1)", expression)
            expression = re.sub(r"∛(\d+(\.\d+)?)", r"self.croot(\1)", expression)
            expression = expression.replace('÷', '/').replace('×', '*')
            expression = expression.replace('%', '/100')
            
            # 定义安全的命名空间
            safe_names = {
                '__builtins__': {},
                'math': math,
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'sqrt': math.sqrt,
                'log': math.log,
                'log10': math.log10,
                'pi': math.pi,
                'e': math.e,
                'self': self
            }
            
            result = eval(expression, safe_names)
            result_str = str(result)
            
            # 如果是整数，显示为整数
            if isinstance(result, float) and result == int(result):
                result_str = str(int(result))
            
            self.entry_text.set(result_str)
            self.status_var.set("计算完成")
            
            # 保存到历史
            self.add_to_history(original_expression, result_str)
            
            # 自动复制结果到剪贴板
            if self.auto_copy_result.get():
                self.root.clipboard_clear()
                self.root.clipboard_append(result_str)
                self.status_var.set("结果已复制到剪贴板")
                
        except Exception as e:
            print(f"Error: {e}")
            self.entry_text.set("错误")
            self.status_var.set("计算错误")
    
    # 剪贴板功能
    def monitor_clipboard(self):
        if not self.clipboard_enabled.get():
            return
        
        try:
            current_content = self.root.clipboard_get()
            
            # 检查剪贴板内容是否变化
            if current_content != self.last_clipboard_content:
                self.last_clipboard_content = current_content
                
                # 尝试解析为数字或表达式
                if self.is_valid_number_or_expression(current_content):
                    current_entry = self.entry_text.get()
                    if not current_entry:  # 只有输入框为空时才自动粘贴
                        self.entry_text.set(current_content.strip())
                        self.status_var.set("已从剪贴板粘贴")
        
        except tk.TclError:
            pass  # 剪贴板为空或不可用
        
        # 每500ms检查一次
        self.root.after(500, self.monitor_clipboard)
    
    def is_valid_number_or_expression(self, text):
        text = text.strip()
        if not text:
            return False
        
        # 检查是否是纯数字
        try:
            float(text.replace(',', ''))
            return True
        except:
            pass
        
        # 检查是否是简单的数学表达式
        simple_pattern = r'^[\d+\-*/().\s%]+$'
        if re.match(simple_pattern, text):
            return True
        
        return False
    
    def toggle_clipboard_monitor(self):
        if self.clipboard_enabled.get():
            self.monitor_clipboard()
            self.status_var.set("剪贴板监控已启用")
        else:
            self.status_var.set("剪贴板监控已禁用")
    
    # 历史记录功能
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history(self):
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史失败: {e}")
    
    def add_to_history(self, expression, result):
        history_item = {
            'expression': expression,
            'result': result,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.history.insert(0, history_item)
        
        # 只保留最近100条
        if len(self.history) > 100:
            self.history = self.history[:100]
        
        self.save_history()
    
    def clear_history(self):
        if messagebox.askyesno("确认", "确定要清除所有计算历史吗？"):
            self.history = []
            self.save_history()
            self.status_var.set("历史已清除")
    
    def show_history_window(self):
        history_win = tk.Toplevel(self.root)
        history_win.title("计算历史")
        history_win.geometry("500x400")
        history_win.transient(self.root)
        
        # 搜索框
        search_frame = ttk.Frame(history_win)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT)
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(search_frame, text="搜索", 
                  command=lambda: self.filter_history(history_tree, search_var.get())).pack(side=tk.LEFT)
        ttk.Button(search_frame, text="重置",
                  command=lambda: self.refresh_history_tree(history_tree)).pack(side=tk.LEFT, padx=5)
        
        # 历史列表
        columns = ('timestamp', 'expression', 'result')
        history_tree = ttk.Treeview(history_win, columns=columns, show='headings', height=15)
        
        history_tree.heading('timestamp', text='时间')
        history_tree.heading('expression', text='表达式')
        history_tree.heading('result', text='结果')
        
        history_tree.column('timestamp', width=150)
        history_tree.column('expression', width=200)
        history_tree.column('result', width=100)
        
        history_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(history_win, orient=tk.VERTICAL, command=history_tree.yview)
        history_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 填充历史数据
        self.refresh_history_tree(history_tree)
        
        # 按钮框架
        btn_frame = ttk.Frame(history_win)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(btn_frame, text="复用公式", 
                  command=lambda: self.reuse_formula(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="复制结果",
                  command=lambda: self.copy_history_result(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="批量计算",
                  command=lambda: self.batch_calculate_from_history(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="删除选中",
                  command=lambda: self.delete_history_item(history_tree)).pack(side=tk.LEFT, padx=5)
        
        # 双击复用
        history_tree.bind('<Double-1>', lambda e: self.reuse_formula(history_tree))
    
    def refresh_history_tree(self, tree):
        # 清空现有项
        for item in tree.get_children():
            tree.delete(item)
        
        # 添加所有历史
        for item in self.history:
            tree.insert('', tk.END, values=(
                item.get('timestamp', ''),
                item.get('expression', ''),
                item.get('result', '')
            ))
    
    def filter_history(self, tree, keyword):
        for item in tree.get_children():
            tree.delete(item)
        
        keyword = keyword.lower()
        for item in self.history:
            expr = item.get('expression', '').lower()
            result = item.get('result', '').lower()
            if keyword in expr or keyword in result:
                tree.insert('', tk.END, values=(
                    item.get('timestamp', ''),
                    item.get('expression', ''),
                    item.get('result', '')
                ))
    
    def reuse_formula(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条历史记录")
            return
        
        item = tree.item(selected[0])
        expression = item['values'][1]
        self.entry_text.set(expression)
        self.status_var.set(f"已复用公式: {expression}")
    
    def copy_history_result(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条历史记录")
            return
        
        item = tree.item(selected[0])
        result = item['values'][2]
        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.status_var.set(f"已复制结果: {result}")
    
    def delete_history_item(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条历史记录")
            return
        
        item = tree.item(selected[0])
        timestamp = item['values'][0]
        expression = item['values'][1]
        
        # 从历史列表中删除
        self.history = [h for h in self.history 
                       if not (h.get('timestamp') == timestamp and h.get('expression') == expression)]
        self.save_history()
        
        # 从树中删除
        tree.delete(selected[0])
        self.status_var.set("已删除历史记录")
    
    # 批量计算
    def batch_calculate_from_history(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要批量计算的历史记录")
            return
        
        expressions = []
        for item_id in selected:
            item = tree.item(item_id)
            expressions.append(item['values'][1])
        
        self.show_batch_calc_window(expressions)
    
    def show_batch_calc_window(self, initial_expressions=None):
        batch_win = tk.Toplevel(self.root)
        batch_win.title("批量计算")
        batch_win.geometry("600x450")
        batch_win.transient(self.root)
        
        # 说明标签
        ttk.Label(batch_win, text="每行输入一个表达式，点击开始计算:").pack(anchor=tk.W, padx=10, pady=5)
        
        # 输入区域
        input_frame = ttk.Frame(batch_win)
        input_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        text_widget = tk.Text(input_frame, width=60, height=10, font=("Consolas", 10))
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scroll_y = ttk.Scrollbar(input_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scroll_y.set)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 填充初始表达式
        if initial_expressions:
            text_widget.insert('1.0', '\n'.join(initial_expressions))
        
        # 结果显示
        ttk.Label(batch_win, text="计算结果:").pack(anchor=tk.W, padx=10, pady=5)
        
        result_frame = ttk.Frame(batch_win)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        result_text = tk.Text(result_frame, width=60, height=8, font=("Consolas", 10), state=tk.DISABLED)
        result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        result_scroll = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=result_text.yview)
        result_text.configure(yscrollcommand=result_scroll.set)
        result_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 按钮
        btn_frame = ttk.Frame(batch_win)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def do_batch_calc():
            input_text = text_widget.get('1.0', tk.END).strip()
            if not input_text:
                messagebox.showwarning("提示", "请输入要计算的表达式")
                return
            
            expressions = [line.strip() for line in input_text.split('\n') if line.strip()]
            results = []
            
            for expr in expressions:
                try:
                    # 使用与主计算器相同的计算逻辑
                    calc_expr = expr
                    calc_expr = re.sub(r"√(\d+(\.\d+)?)", r"self.sqrt(\1)", calc_expr)
                    calc_expr = re.sub(r"∛(\d+(\.\d+)?)", r"self.croot(\1)", calc_expr)
                    calc_expr = calc_expr.replace('÷', '/').replace('×', '*')
                    calc_expr = calc_expr.replace('%', '/100')
                    
                    safe_names = {
                        '__builtins__': {},
                        'math': math,
                        'sin': math.sin,
                        'cos': math.cos,
                        'tan': math.tan,
                        'sqrt': math.sqrt,
                        'log': math.log,
                        'log10': math.log10,
                        'pi': math.pi,
                        'e': math.e,
                        'self': self
                    }
                    
                    result = eval(calc_expr, safe_names)
                    if isinstance(result, float) and result == int(result):
                        result = int(result)
                    results.append(f"{expr} = {result}")
                    
                    # 添加到历史
                    self.add_to_history(expr, str(result))
                    
                except Exception as e:
                    results.append(f"{expr} = 错误: {e}")
            
            # 显示结果
            result_text.configure(state=tk.NORMAL)
            result_text.delete('1.0', tk.END)
            result_text.insert('1.0', '\n'.join(results))
            result_text.configure(state=tk.DISABLED)
        
        ttk.Button(btn_frame, text="开始计算", command=do_batch_calc).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="清空", command=lambda: text_widget.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="复制结果", 
                  command=lambda: self.copy_text_widget(result_text)).pack(side=tk.LEFT, padx=5)
    
    def copy_text_widget(self, widget):
        content = widget.get('1.0', tk.END).strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.status_var.set("结果已复制")
    
    # 窗口置顶和迷你模式
    def toggle_topmost(self):
        self.root.attributes('-topmost', self.is_topmost.get())
        if self.is_topmost.get():
            self.status_var.set("窗口已置顶")
        else:
            self.status_var.set("窗口已取消置顶")
    
    def toggle_mini_mode(self):
        if self.is_mini_mode.get():
            self.switch_to_mini_mode()
        else:
            self.switch_to_normal_mode()
    
    def switch_to_mini_mode(self):
        # 隐藏主界面
        self.main_frame.pack_forget()
        
        # 创建迷你界面
        self.mini_frame = ttk.Frame(self.root)
        self.mini_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 迷你模式显示
        mini_entry = ttk.Entry(self.mini_frame, textvariable=self.entry_text,
                                font=("Arial", 16), justify="right")
        mini_entry.pack(fill=tk.X, ipady=5, pady=5)
        
        # 迷你按钮行
        btn_row = ttk.Frame(self.mini_frame)
        btn_row.pack(fill=tk.X)
        
        # 只保留必要按钮
        ttk.Button(btn_row, text="C", width=5, command=self.clear).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_row, text="=", width=5, command=self.calculate).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_row, text="退出迷你", width=10, 
                  command=lambda: self.exit_mini_mode()).pack(side=tk.RIGHT, padx=2)
        
        # 调整窗口大小
        self.root.geometry(f"{self.mini_size[0]}x{self.mini_size[1]}")
        self.status_var.set("迷你模式")
        
        # 保持置顶
        if not self.is_topmost.get():
            self.is_topmost.set(True)
            self.toggle_topmost()
    
    def switch_to_normal_mode(self):
        if hasattr(self, 'mini_frame'):
            self.mini_frame.pack_forget()
        
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.root.geometry(f"{self.normal_size[0]}x{self.normal_size[1]}")
        self.status_var.set("正常模式")
    
    def exit_mini_mode(self):
        self.is_mini_mode.set(False)
        self.switch_to_normal_mode()
    
    # 自然语言计算
    def show_nlp_window(self):
        nlp_win = tk.Toplevel(self.root)
        nlp_win.title("自然语言计算")
        nlp_win.geometry("500x350")
        nlp_win.transient(self.root)
        
        ttk.Label(nlp_win, text="输入中文描述，例如：", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=5)
        
        examples = [
            "123加456等于多少",
            "10乘以5减去3",
            "2的平方是多少",
            "16的平方根",
            "100的百分之二十",
            "sin(30度)等于多少"
        ]
        
        example_frame = ttk.Frame(nlp_win)
        example_frame.pack(fill=tk.X, padx=10)
        for ex in examples:
            ttk.Label(example_frame, text=f"• {ex}", font=("Arial", 9)).pack(anchor=tk.W)
        
        ttk.Label(nlp_win, text="\n请输入您的问题:", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=5)
        
        # 输入框
        input_frame = ttk.Frame(nlp_win)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        nlp_entry = ttk.Entry(input_frame, font=("Arial", 12))
        nlp_entry.pack(fill=tk.X, ipady=5)
        nlp_entry.focus_set()
        
        # 结果显示
        result_frame = ttk.LabelFrame(nlp_win, text="解析结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        result_var = tk.StringVar(value="等待输入...")
        result_label = ttk.Label(result_frame, textvariable=result_var, 
                                  font=("Arial", 12), wraplength=450)
        result_label.pack(fill=tk.BOTH, expand=True)
        
        def process_nlp():
            text = nlp_entry.get().strip()
            if not text:
                messagebox.showwarning("提示", "请输入问题")
                return
            
            expression, result = self.parse_natural_language(text)
            if expression:
                result_var.set(f"解析为: {expression}\n\n计算结果: {result}")
                self.entry_text.set(result)
                self.add_to_history(expression, result)
            else:
                result_var.set("无法解析您的问题，请尝试其他表述方式")
        
        def on_enter(event):
            process_nlp()
        
        nlp_entry.bind('<Return>', on_enter)
        
        # 按钮
        btn_frame = ttk.Frame(nlp_win)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(btn_frame, text="解析计算", command=process_nlp).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="清空", command=lambda: nlp_entry.delete(0, tk.END)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="复制结果", 
                  command=lambda: self.copy_to_clipboard(result_var.get())).pack(side=tk.LEFT, padx=5)
    
    def parse_natural_language(self, text):
        text = text.lower()
        
        # 去除常见前缀
        prefixes = ['请问', '计算', '帮我算一下', '告诉我', '等于多少', '是多少', '的结果', '等于', '是']
        for prefix in prefixes:
            text = text.replace(prefix, '')
        
        text = text.strip()
        
        # 定义替换规则
        replacements = [
            (r'(\d+)\s*加\s*(\d+)', r'\1+\2'),
            (r'(\d+)\s*加上\s*(\d+)', r'\1+\2'),
            (r'(\d+)\s*减\s*(\d+)', r'\1-\2'),
            (r'(\d+)\s*减去\s*(\d+)', r'\1-\2'),
            (r'(\d+)\s*乘\s*(\d+)', r'\1*\2'),
            (r'(\d+)\s*乘以\s*(\d+)', r'\1*\2'),
            (r'(\d+)\s*除\s*(\d+)', r'\1/\2'),
            (r'(\d+)\s*除以\s*(\d+)', r'\1/\2'),
            (r'(\d+)\s*的平方', r'\1**2'),
            (r'(\d+)\s*平方', r'\1**2'),
            (r'(\d+)\s*的立方', r'\1**3'),
            (r'(\d+)\s*立方', r'\1**3'),
            (r'(\d+)\s*的平方根', r'sqrt(\1)'),
            (r'(\d+)\s*平方根', r'sqrt(\1)'),
            (r'(\d+)\s*的立方根', r'croot(\1)'),
            (r'(\d+)\s*立方根', r'croot(\1)'),
            (r'(\d+)\s*的百分之?(\d+)', r'\1*\2/100'),
            (r'百分之?(\d+)\s*的?(\d+)', r'\2*\1/100'),
            (r'(\d+)\s*\^?\s*(\d+)', r'\1**\2'),
            (r'(\d+)\s*的?(\d+)\s*次方', r'\1**\2'),
        ]
        
        expression = text
        for pattern, replacement in replacements:
            expression = re.sub(pattern, replacement, expression)
        
        # 处理三角函数
        trig_mapping = {
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            '正弦': math.sin,
            '余弦': math.cos,
            '正切': math.tan
        }
        
        # 检查是否有角度单位
        is_degree = '度' in expression or '°' in expression
        
        # 提取三角函数
        for trig_name, trig_func in trig_mapping.items():
            if trig_name in expression:
                # 提取数字
                match = re.search(r'(?:sin|cos|tan|正弦|余弦|正切)[\(（]?(\d+\.?\d*)[\)）]?', expression)
                if match:
                    num = float(match.group(1))
                    if is_degree:
                        num = math.radians(num)
                    try:
                        result = trig_func(num)
                        return f"{trig_name}({match.group(1)}{'°' if is_degree else ''})", self.format_result(result)
                    except:
                        pass
        
        # 尝试计算表达式
        try:
            # 使用与主计算器相同的逻辑
            calc_expr = expression
            calc_expr = re.sub(r"√(\d+(\.\d+)?)", r"self.sqrt(\1)", calc_expr)
            calc_expr = re.sub(r"∛(\d+(\.\d+)?)", r"self.croot(\1)", calc_expr)
            calc_expr = calc_expr.replace('÷', '/').replace('×', '*')
            calc_expr = calc_expr.replace('%', '/100')
            
            safe_names = {
                '__builtins__': {},
                'math': math,
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'sqrt': math.sqrt,
                'log': math.log,
                'log10': math.log10,
                'pi': math.pi,
                'e': math.e,
                'self': self
            }
            
            result = eval(calc_expr, safe_names)
            return expression, self.format_result(result)
            
        except Exception as e:
            print(f"NLP解析错误: {e}")
            return None, None
    
    def format_result(self, result):
        if isinstance(result, float) and result == int(result):
            return str(int(result))
        return str(result)
    
    def copy_to_clipboard(self, text):
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("已复制到剪贴板")


def main():
    root = tk.Tk()
    app = CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
