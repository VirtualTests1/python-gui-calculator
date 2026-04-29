import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import math
import re
import json
import os
from datetime import datetime
import threading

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
        self.history = None  # 延迟加载
        self.last_clipboard_content = None
        
        # 正常模式尺寸
        self.normal_size = (400, 500)
        self.mini_size = (300, 100)
        
        # 延迟初始化的组件标记
        self._history_loaded = False
        self._clipboard_monitoring = False
        
        # 创建样式
        self.setup_styles()
        
        # 创建UI
        self.create_menu()
        self.create_widgets()
        
        # 延迟加载非关键组件
        self.root.after(100, self.lazy_initialize)
    
    def setup_styles(self):
        """配置应用程序样式"""
        style = ttk.Style()
        
        # 尝试使用现代主题
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'alt' in available_themes:
            style.theme_use('alt')
        
        # 配置按钮样式
        style.configure('TButton', 
                       font=('Microsoft YaHei UI', 10),
                       padding=5)
        
        # 配置标签样式
        style.configure('TLabel', 
                       font=('Microsoft YaHei UI', 10))
        
        # 配置输入框样式
        style.configure('TEntry', 
                       font=('Microsoft YaHei UI', 10))
        
        # 配置框架样式
        style.configure('TLabelframe', 
                       font=('Microsoft YaHei UI', 10, 'bold'))
        
        # 配置树形视图样式
        style.configure('Treeview', 
                       font=('Microsoft YaHei UI', 9),
                       rowheight=25)
        style.configure('Treeview.Heading', 
                       font=('Microsoft YaHei UI', 10, 'bold'))
    
    def lazy_initialize(self):
        """延迟初始化非关键组件"""
        def load_history_async():
            if not self._history_loaded:
                self.history = self.load_history()
                self._history_loaded = True
        
        # 在后台线程加载历史
        history_thread = threading.Thread(target=load_history_async, daemon=True)
        history_thread.start()
        
        # 延迟启动剪贴板监控
        if self.clipboard_enabled.get():
            self.root.after(500, self.start_clipboard_monitor)
    
    def create_menu(self):
        menubar = tk.Menu(self.root, font=('Microsoft YaHei UI', 10))
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="📁 文件", menu=file_menu)
        file_menu.add_command(label="🗑️ 清除历史", command=self.clear_history)
        file_menu.add_separator()
        file_menu.add_command(label="🚪 退出", command=self.root.quit)
        
        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="👁️ 视图", menu=view_menu)
        view_menu.add_checkbutton(label="📌 窗口置顶", variable=self.is_topmost, 
                                   command=self.toggle_topmost)
        view_menu.add_checkbutton(label="🔍 迷你模式", variable=self.is_mini_mode,
                                   command=self.toggle_mini_mode)
        
        # 设置菜单
        settings_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="⚙️ 设置", menu=settings_menu)
        settings_menu.add_checkbutton(label="📋 剪贴板自动粘贴", variable=self.clipboard_enabled,
                                       command=self.toggle_clipboard_monitor)
        settings_menu.add_checkbutton(label="📋 自动复制结果", variable=self.auto_copy_result)
        
        # 工具菜单 - 添加分隔和图标
        tools_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="🛠️ 工具", menu=tools_menu)
        
        # 历史管理组
        tools_menu.add_command(label="📜 显示历史", command=self.show_history_window)
        tools_menu.add_command(label="📊 批量计算", command=self.show_batch_calc_window)
        tools_menu.add_separator()
        
        # 高级功能组
        tools_menu.add_command(label="💬 自然语言计算", command=self.show_nlp_window)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="❓ 帮助", menu=help_menu)
        help_menu.add_command(label="📖 使用说明", command=self.show_help)
        help_menu.add_separator()
        help_menu.add_command(label="ℹ️ 关于", command=self.show_about)
    
    def create_widgets(self):
        # 主容器 - 使用网格布局
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置主窗口网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 配置主框架网格
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)  # 按钮区域可伸缩
        
        # 输入框区域
        entry_frame = ttk.Frame(self.main_frame)
        entry_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        entry_frame.columnconfigure(0, weight=1)
        
        self.entry_text = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.entry_text, 
                                font=("Consolas", 20), justify="right")
        self.entry.grid(row=0, column=0, sticky=(tk.W, tk.E), ipady=10)
        
        # 按钮框架
        buttons_frame = ttk.Frame(self.main_frame)
        buttons_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重 - 6行5列
        for i in range(6):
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
                                relief=tk.SUNKEN, anchor=tk.W, 
                                font=('Microsoft YaHei UI', 9))
        status_bar.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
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
    def start_clipboard_monitor(self):
        if not self._clipboard_monitoring and self.clipboard_enabled.get():
            self._clipboard_monitoring = True
            self.monitor_clipboard()
    
    def monitor_clipboard(self):
        if not self.clipboard_enabled.get():
            self._clipboard_monitoring = False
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
            self.start_clipboard_monitor()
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
                json.dump(self.history if self.history else [], f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存历史失败: {e}")
    
    def add_to_history(self, expression, result):
        # 确保历史已加载
        if self.history is None:
            self.history = self.load_history()
        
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
            if self.history is None:
                self.history = []
            else:
                self.history.clear()
            self.save_history()
            self.status_var.set("历史已清除")
    
    def show_history_window(self):
        # 确保历史已加载
        if self.history is None:
            self.history = self.load_history()
        
        history_win = tk.Toplevel(self.root)
        history_win.title("计算历史")
        history_win.geometry("600x450")
        history_win.minsize(500, 400)
        history_win.transient(self.root)
        
        # 配置窗口网格
        history_win.columnconfigure(0, weight=1)
        history_win.rowconfigure(1, weight=1)  # 树视图可伸缩
        
        # 搜索框区域
        search_frame = ttk.Frame(history_win, padding="10")
        search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        search_frame.columnconfigure(1, weight=1)  # 输入框可伸缩
        
        ttk.Label(search_frame, text="🔍 搜索:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var)
        search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(search_frame, text="搜索", 
                  command=lambda: self.filter_history(history_tree, search_var.get())).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(search_frame, text="重置",
                  command=lambda: self.refresh_history_tree(history_tree)).grid(row=0, column=3)
        
        # 历史列表区域
        tree_frame = ttk.Frame(history_win, padding="10")
        tree_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # 历史列表
        columns = ('timestamp', 'expression', 'result')
        history_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        history_tree.heading('timestamp', text='⏰ 时间')
        history_tree.heading('expression', text='📝 表达式')
        history_tree.heading('result', text='📊 结果')
        
        history_tree.column('timestamp', width=150, minwidth=140)
        history_tree.column('expression', width=280, minwidth=150)
        history_tree.column('result', width=120, minwidth=80)
        
        history_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=history_tree.yview)
        scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=history_tree.xview)
        history_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # 填充历史数据
        self.refresh_history_tree(history_tree)
        
        # 按钮框架
        btn_frame = ttk.Frame(history_win, padding="10")
        btn_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(btn_frame, text="📝 复用公式", 
                  command=lambda: self.reuse_formula(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 复制结果",
                  command=lambda: self.copy_history_result(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 批量计算",
                  command=lambda: self.batch_calculate_from_history(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ 删除选中",
                  command=lambda: self.delete_history_item(history_tree)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ 关闭",
                  command=history_win.destroy).pack(side=tk.RIGHT, padx=5)
        
        # 双击复用
        history_tree.bind('<Double-1>', lambda e: self.reuse_formula(history_tree))
        # 回车键复用
        history_tree.bind('<Return>', lambda e: self.reuse_formula(history_tree))
        
        # 设置焦点
        search_entry.focus_set()
    
    def refresh_history_tree(self, tree):
        # 清空现有项
        for item in tree.get_children():
            tree.delete(item)
        
        # 确保历史已加载
        if self.history is None:
            self.history = self.load_history()
        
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
        
        # 确保历史已加载
        if self.history is None:
            self.history = self.load_history()
        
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
        
        if not messagebox.askyesno("确认", "确定要删除选中的历史记录吗？"):
            return
        
        # 确保历史已加载
        if self.history is None:
            self.history = self.load_history()
        
        items_to_delete = []
        for item_id in selected:
            item = tree.item(item_id)
            timestamp = item['values'][0]
            expression = item['values'][1]
            items_to_delete.append((timestamp, expression))
        
        # 从历史列表中删除
        self.history = [h for h in self.history 
                       if not any(h.get('timestamp') == ts and h.get('expression') == expr 
                                  for ts, expr in items_to_delete)]
        self.save_history()
        
        # 从树中删除
        for item_id in selected:
            tree.delete(item_id)
        
        self.status_var.set(f"已删除 {len(selected)} 条历史记录")
    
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
        batch_win.geometry("700x500")
        batch_win.minsize(600, 400)
        batch_win.transient(self.root)
        
        # 配置窗口网格
        batch_win.columnconfigure(0, weight=1)
        batch_win.rowconfigure(1, weight=1)  # 输入区域可伸缩
        batch_win.rowconfigure(3, weight=1)  # 结果区域可伸缩
        
        # 说明标签
        ttk.Label(batch_win, text="📝 每行输入一个表达式，点击开始计算:", 
                  font=('Microsoft YaHei UI', 10, 'bold')).grid(
                      row=0, column=0, sticky=tk.W, padx=10, pady=(10, 5))
        
        # 输入区域
        input_frame = ttk.LabelFrame(batch_win, text="输入表达式", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=5)
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(0, weight=1)
        
        text_widget = tk.Text(input_frame, width=60, height=8, font=("Consolas", 10),
                             wrap=tk.WORD)
        text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scroll_y_input = ttk.Scrollbar(input_frame, orient=tk.VERTICAL, command=text_widget.yview)
        scroll_x_input = ttk.Scrollbar(input_frame, orient=tk.HORIZONTAL, command=text_widget.xview)
        text_widget.configure(yscrollcommand=scroll_y_input.set, xscrollcommand=scroll_x_input.set)
        scroll_y_input.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scroll_x_input.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # 填充初始表达式
        if initial_expressions:
            text_widget.insert('1.0', '\n'.join(initial_expressions))
        
        # 按钮区域
        btn_frame = ttk.Frame(batch_win)
        btn_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # 结果显示
        ttk.Label(batch_win, text="📊 计算结果:", 
                  font=('Microsoft YaHei UI', 10, 'bold')).grid(
                      row=3, column=0, sticky=tk.W, padx=10, pady=(10, 5))
        
        result_frame = ttk.LabelFrame(batch_win, text="计算结果", padding="10")
        result_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        result_text = tk.Text(result_frame, width=60, height=8, font=("Consolas", 10), 
                              state=tk.DISABLED, wrap=tk.WORD)
        result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        result_scroll_y = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=result_text.yview)
        result_scroll_x = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL, command=result_text.xview)
        result_text.configure(yscrollcommand=result_scroll_y.set, xscrollcommand=result_scroll_x.set)
        result_scroll_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        result_scroll_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # 按钮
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
        
        ttk.Button(btn_frame, text="▶️ 开始计算", command=do_batch_calc).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ 清空", command=lambda: text_widget.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 复制结果", 
                  command=lambda: self.copy_text_widget(result_text)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ 关闭", 
                  command=batch_win.destroy).pack(side=tk.RIGHT, padx=5)
        
        # 设置焦点
        text_widget.focus_set()
    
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
        self.main_frame.grid_forget()
        
        # 创建迷你界面
        self.mini_frame = ttk.Frame(self.root, padding="5")
        self.mini_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置迷你框架网格
        self.mini_frame.columnconfigure(0, weight=1)
        self.mini_frame.rowconfigure(0, weight=1)
        self.mini_frame.rowconfigure(1, weight=1)
        
        # 迷你模式显示
        mini_entry = ttk.Entry(self.mini_frame, textvariable=self.entry_text,
                                font=("Consolas", 16), justify="right")
        mini_entry.grid(row=0, column=0, columnspan=4, sticky=(tk.W, tk.E), ipady=5, pady=5)
        
        # 迷你按钮行
        ttk.Button(self.mini_frame, text="C", width=8, command=self.clear).grid(
            row=1, column=0, padx=2, pady=2, sticky=(tk.W, tk.E))
        ttk.Button(self.mini_frame, text="=", width=8, command=self.calculate).grid(
            row=1, column=1, padx=2, pady=2, sticky=(tk.W, tk.E))
        ttk.Button(self.mini_frame, text="退出迷你", width=10, 
                  command=lambda: self.exit_mini_mode()).grid(
                      row=1, column=3, padx=2, pady=2, sticky=(tk.W, tk.E))
        
        # 配置列权重
        for i in range(4):
            self.mini_frame.columnconfigure(i, weight=1)
        
        # 调整窗口大小
        self.root.geometry(f"{self.mini_size[0]}x{self.mini_size[1]}")
        self.status_var.set("迷你模式")
        
        # 保持置顶
        if not self.is_topmost.get():
            self.is_topmost.set(True)
            self.toggle_topmost()
    
    def switch_to_normal_mode(self):
        if hasattr(self, 'mini_frame'):
            self.mini_frame.grid_forget()
            delattr(self, 'mini_frame')
        
        # 重新配置主框架
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.geometry(f"{self.normal_size[0]}x{self.normal_size[1]}")
        self.status_var.set("正常模式")
    
    def exit_mini_mode(self):
        self.is_mini_mode.set(False)
        self.switch_to_normal_mode()
    
    # 自然语言计算
    def show_nlp_window(self):
        nlp_win = tk.Toplevel(self.root)
        nlp_win.title("自然语言计算")
        nlp_win.geometry("600x500")
        nlp_win.minsize(500, 400)
        nlp_win.transient(self.root)
        
        # 配置窗口网格
        nlp_win.columnconfigure(0, weight=1)
        nlp_win.rowconfigure(2, weight=1)  # 输入区域
        nlp_win.rowconfigure(4, weight=1)  # 结果区域
        
        # 标题
        ttk.Label(nlp_win, text="💬 自然语言计算", 
                  font=('Microsoft YaHei UI', 12, 'bold')).grid(
                      row=0, column=0, sticky=tk.W, padx=15, pady=(15, 10))
        
        # 示例说明
        example_frame = ttk.LabelFrame(nlp_win, text="使用示例", padding="10")
        example_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=15, pady=5)
        example_frame.columnconfigure(0, weight=1)
        example_frame.columnconfigure(1, weight=1)
        
        examples = [
            "123加456等于多少",
            "10乘以5减去3",
            "2的平方是多少",
            "16的平方根",
            "100的百分之二十",
            "sin(30度)等于多少"
        ]
        
        for i, ex in enumerate(examples):
            col = i % 2
            row = i // 2
            ttk.Label(example_frame, text=f"• {ex}", 
                      font=('Microsoft YaHei UI', 9)).grid(
                          row=row, column=col, sticky=tk.W, padx=5, pady=2)
        
        # 输入区域
        input_frame = ttk.LabelFrame(nlp_win, text="请输入您的问题", padding="10")
        input_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=15, pady=5)
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(0, weight=1)
        
        nlp_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 12))
        nlp_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), ipady=8)
        nlp_entry.focus_set()
        
        # 按钮区域
        btn_frame = ttk.Frame(nlp_win)
        btn_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), padx=15, pady=10)
        
        # 结果显示
        result_frame = ttk.LabelFrame(nlp_win, text="解析结果", padding="10")
        result_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=15, pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        result_var = tk.StringVar(value="等待输入...")
        result_label = ttk.Label(result_frame, textvariable=result_var, 
                                  font=("Microsoft YaHei UI", 11), wraplength=550,
                                  justify=tk.LEFT)
        result_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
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
        ttk.Button(btn_frame, text="▶️ 解析计算", command=process_nlp).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ 清空", command=lambda: [
            nlp_entry.delete(0, tk.END),
            result_var.set("等待输入...")
        ]).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 复制结果", 
                  command=lambda: self.copy_to_clipboard(result_var.get())).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ 关闭", 
                  command=nlp_win.destroy).pack(side=tk.RIGHT, padx=5)
        
        # 底部状态栏
        ttk.Label(nlp_win, text="提示: 按 Enter 键快速计算", 
                  font=('Microsoft YaHei UI', 9), foreground='gray').grid(
                      row=5, column=0, sticky=tk.W, padx=15, pady=(5, 15))
    
    def parse_natural_language(self, text):
        text = text.lower()
        
        # 去除常见前缀
        prefixes = ['请问', '计算', '帮我算一下', '告诉我', '等于多少', '是多少', '的结果', '等于', '是', '呢', '啊', '?']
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
    
    # 帮助和关于
    def show_help(self):
        help_win = tk.Toplevel(self.root)
        help_win.title("使用说明")
        help_win.geometry("500x400")
        help_win.minsize(400, 300)
        help_win.transient(self.root)
        
        # 配置窗口网格
        help_win.columnconfigure(0, weight=1)
        help_win.rowconfigure(0, weight=1)
        
        # 帮助文本
        help_text = """
📖 智能计算器 使用说明

🔢 基本运算:
• 支持 +, -, ×, ÷, %, ^(幂运算)
• 支持 √(平方根), ∛(立方根)
• 支持 sin, cos, tan 三角函数

📋 剪贴板功能:
• 复制数字或表达式会自动粘贴到输入框
• 计算结果自动复制到剪贴板
• 可在设置菜单中启用/禁用

📜 历史记录:
• 自动保存最近100条计算记录
• 支持搜索、复用、批量计算
• 双击记录可快速复用公式

👁️ 视图选项:
• 窗口置顶: 计算器始终在最上层
• 迷你模式: 缩小为紧凑的迷你条

💬 自然语言计算:
• 支持用中文描述计算需求
• 例如: "123加456等于多少"
• 例如: "100的百分之二十"

⌨️ 快捷键:
• Enter: 计算(在部分窗口)
• 双击历史记录: 复用公式
        """
        
        # 创建带滚动条的文本框
        text_frame = ttk.Frame(help_win, padding="10")
        text_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        text_widget = tk.Text(text_frame, font=('Microsoft YaHei UI', 10), 
                              wrap=tk.WORD, state=tk.DISABLED)
        text_widget.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 插入文本
        text_widget.configure(state=tk.NORMAL)
        text_widget.insert('1.0', help_text)
        text_widget.configure(state=tk.DISABLED)
        
        # 关闭按钮
        ttk.Button(help_win, text="关闭", command=help_win.destroy).grid(
            row=1, column=0, pady=10)
    
    def show_about(self):
        messagebox.showinfo(
            "关于 智能计算器",
            "智能计算器 v2.0\n\n"
            "功能特性:\n"
            "• 智能剪贴板联动\n"
            "• 计算历史记录管理\n"
            "• 自然语言计算\n"
            "• 批量计算\n"
            "• 窗口置顶与迷你模式\n\n"
            "基于 Python Tkinter 开发\n"
            "© 2024 智能计算器"
        )


def main():
    root = tk.Tk()
    
    # 设置应用程序图标（如果有的话）
    # root.iconbitmap('calculator.ico')
    
    app = CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
