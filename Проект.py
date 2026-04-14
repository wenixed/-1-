import pandas as pd  #для работы с данными в таблицах
import tkinter as tk  #создание графического интерфейса
from tkinter import ttk  #доп. элементы интерфейса
import customtkinter as ctk  #для красивых элементов интерфейса
import matplotlib.pyplot as plt  #графики
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  #для встраивания графиков в интерфейс
from collections import Counter  #подсчет частоты ответов
import re  #для работы с регулярными выражениями
import numpy as np  #для математических операций(непосредственно анализа по графикам)


class DataAnalyzerApp(ctk.CTk):
    def __init__(self):
        #внешний вид приложения
        ctk.set_appearance_mode("dark")  #темная тема
        super().__init__()  #вызываем конструктор родительского класса

        #палитра
        self.bg_color = "#121212"  #цвет фона
        self.sidebar_color = "#1E1E1E"  #цвет боковой панели
        self.card_color = "#252525"  #цвет карточек
        self.primary_color = "#6200EE"  #основной цвет (фиолетовый)
        self.text_color = "#FFFFFF"  #цвет текста
        self.border_color = "#3700B3"  #цвет границ
        self.hover_color = "#BB86FC"  #цвет при наведении

        #шрифты
        self.title_font = ("Segoe UI", 16, "bold")  #заголовки
        self.header_font = ("Segoe UI", 14, "bold")  #подзаголовки
        self.base_font = ("Segoe UI", 12)  #основной шрифт
        self.button_font = ("Segoe UI", 12, "bold")  #кнопоки

        #главное окно
        self.title("Анализатор данных")  #заголовок
        self.geometry("1200x800")  #размер окна
        self.minsize(1000, 700)  #минимальный размер
        self.configure(fg_color=self.bg_color)  #цвет фона

        #загрузка данных
        self.df = self.load_data()
        #получаем список вопросов (убираем колонку "Отметка времени")
        self.questions = [col for col in self.df.columns if col != "Отметка времени"]
        self.current_filters = {}  #текущие фильтры
        self.filter_vars = {}  #переменные для чекбоксов

        #создание элементов интерфейса
        self.create_sidebar()  #боковая панель
        self.create_main_panel()  #основная панель

    def create_main_panel(self):#функция для создания главной панели (графики)
        #основная панель для графиков
        main_frame = ctk.CTkFrame(self, corner_radius=16, fg_color=self.bg_color)
        main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 20), pady=20)

        #карточка для графиков
        self.graph_card = ctk.CTkFrame(main_frame, corner_radius=16,
                                       fg_color=self.card_color, border_width=1,
                                       border_color=self.border_color,
                                       height=700)  # Фиксированная высота
        self.graph_card.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        #заголовок
        self.analysis_header = ctk.CTkLabel(self.graph_card, text="АНАЛИЗ ДАННЫХ",
                                            text_color=self.text_color,
                                            font=self.header_font)
        self.analysis_header.pack(pady=(15, 10), padx=12, anchor="center")

        # Контейнер для графиков с возможностью прокрутки
        self.graph_container = ctk.CTkFrame(self.graph_card, fg_color="transparent")
        self.graph_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Canvas и Scrollbar для прокрутки
        self.graph_canvas = tk.Canvas(self.graph_container, bg=self.card_color, highlightthickness=0)
        self.graph_scrollbar = ctk.CTkScrollbar(self.graph_container,
                                                orientation="vertical",
                                                command=self.graph_canvas.yview,
                                                fg_color=self.card_color,
                                                button_color=self.primary_color,
                                                button_hover_color=self.hover_color)

        self.graph_scrollbar.pack(side="right", fill="y")
        self.graph_canvas.pack(side="left", fill="both", expand=True)

        #фрейм с содержимым внутри Canvas
        self.graph_content_frame = ctk.CTkFrame(self.graph_canvas, fg_color="transparent")
        self.graph_canvas.create_window((0, 0), window=self.graph_content_frame, anchor="nw")

        #настройка области прокрутки
        self.graph_content_frame.bind(
            "<Configure>",
            lambda e: self.graph_canvas.configure(
                scrollregion=self.graph_canvas.bbox("all")
            )
        )
        self.graph_canvas.configure(yscrollcommand=self.graph_scrollbar.set)

        #прокрутка колесиком мыши(для удобства пользователя)
        def on_mousewheel(event):
            self.graph_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.graph_canvas.bind("<Enter>", lambda e: self.graph_canvas.bind_all("<MouseWheel>", on_mousewheel))
        self.graph_canvas.bind("<Leave>", lambda e: self.graph_canvas.unbind_all("<MouseWheel>"))

        #начальное сообщение(чтобы пользователь понял что ему делать в этом приложении)
        self.content_label = ctk.CTkLabel(self.graph_content_frame,
                                          text="Выберите вопросы для анализа",
                                          text_color=self.text_color,
                                          font=("Segoe UI", 16),
                                          justify="center")
        self.content_label.pack(expand=True, pady=200)

    def load_data(self):#функция для загрузки данных
        try:
            #загрузка данных из файла
            df = pd.read_csv(
                "C:/Users/123/PycharmProjects/PythonProject1/akadem uspevaemost (Ответы) - Ответы на форму (1).csv",
                encoding='utf-8')
            return df.dropna(how='all')  #удаляем пустые строки
        except Exception as e:
            tk.messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")#на случай ошибки
            return pd.DataFrame()  #возвращаем пустой DataFrame

    def create_sidebar(self):#основная панель с фильтром и вопросами
        #оковая панель
        sidebar = ctk.CTkFrame(self, width=300, corner_radius=16, fg_color=self.sidebar_color)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(20, 10), pady=20)

        #заголовок
        title_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        title_frame.pack(pady=(20, 15), padx=20, fill=tk.X)
        ctk.CTkLabel(title_frame, text="ПАНЕЛЬ УПРАВЛЕНИЯ", text_color=self.text_color,
                     font=self.title_font).pack(anchor="w")

        #секции боковой панели
        self.create_question_selection(sidebar)  #выбор вопросов
        self.create_filters_section(sidebar)  #фильтры
        self.create_control_buttons(sidebar)  #кнопки управления

        #статус бар внизу
        self.status_label = ctk.CTkLabel(sidebar, text="Готов к работе", text_color="#AAAAAA",
                                         font=("Segoe UI", 11))
        self.status_label.pack(side=tk.BOTTOM, pady=(0, 20))

    def create_question_selection(self, parent):#функция для плашки с вопросами
        #секция для выбора вопросов
        questions_card_outer = ctk.CTkFrame(parent, corner_radius=16, fg_color=self.card_color, border_width=1,
                                            border_color=self.border_color)
        questions_card_outer.pack(fill=tk.X, padx=20, pady=(0, 20))

        #заголовок
        ctk.CTkLabel(questions_card_outer, text="Выберите вопросы для анализа:", text_color=self.text_color,
                     font=self.header_font).pack(pady=(12, 8), padx=12, anchor="w")

        #фрейм со списком вопросов
        inner_frame = ctk.CTkFrame(questions_card_outer, corner_radius=16, fg_color=self.card_color)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        #список вопросов с возможностью множественного выбора
        self.question_listbox = tk.Listbox(inner_frame, selectmode=tk.MULTIPLE, height=6, font=self.base_font,
                                           bg=self.card_color, fg=self.text_color, selectbackground=self.primary_color,
                                           selectforeground=self.text_color, relief="flat", highlightthickness=0,
                                           borderwidth=0, activestyle="none")
        #scrollbar
        scrollbar = ctk.CTkScrollbar(inner_frame, command=self.question_listbox.yview,
                                     fg_color=self.card_color, button_color=self.primary_color,
                                     button_hover_color=self.hover_color)
        self.question_listbox.config(yscrollcommand=scrollbar.set)

        #заполняем список вопросами
        for question in self.questions:
            self.question_listbox.insert(tk.END, question)

        self.question_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        #привязываем обработчик выбора вопроса
        self.question_listbox.bind('<<ListboxSelect>>', self.update_filter_options)

    def create_filters_section(self, parent):#функция для плашки с фильтром
        #секция с фильтром для вопросов
        filters_card = ctk.CTkFrame(parent, corner_radius=16, fg_color=self.card_color,
                                    border_width=1, border_color=self.border_color)
        filters_card.pack(fill=tk.X, padx=20, pady=(0, 20))

        #заголовок
        header_frame = ctk.CTkFrame(filters_card, fg_color="transparent")
        header_frame.pack(fill=tk.X, padx=12, pady=(12, 8))
        ctk.CTkLabel(header_frame, text="Фильтры данных:",
                     text_color=self.text_color,
                     font=self.header_font).pack(side=tk.LEFT, anchor="w")

        #для фильтров с прокруткой
        self.filter_container = ctk.CTkFrame(filters_card, corner_radius=12,
                                             fg_color=self.card_color, height=300)
        self.filter_container.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        #Canvas и Scrollbar для прокрутки
        self.filter_canvas = tk.Canvas(self.filter_container, bg=self.card_color,
                                       highlightthickness=0, bd=0)
        self.filter_scrollbar = ctk.CTkScrollbar(self.filter_container,
                                                 command=self.filter_canvas.yview,
                                                 fg_color=self.card_color,
                                                 button_color=self.primary_color,
                                                 button_hover_color=self.hover_color)

        self.filter_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.filter_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        #фрейм с содержимым фильтров
        self.filter_scrollable_frame = ctk.CTkFrame(self.filter_canvas, fg_color="transparent")
        self.filter_canvas.create_window((0, 0), window=self.filter_scrollable_frame, anchor="nw")

        #область прокрутки
        self.filter_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.filter_canvas.configure(
                scrollregion=self.filter_canvas.bbox("all"),
                width=e.width
            )
        )
        self.filter_canvas.configure(yscrollcommand=self.filter_scrollbar.set)

        #кнопки управления фильтрами
        buttons_frame = ctk.CTkFrame(filters_card, fg_color="transparent")
        buttons_frame.pack(fill=tk.X, padx=12, pady=(5, 10))

        #стиль кнопок
        btn_style = {
            "width": 90,
            "height": 28,
            "corner_radius": 8,
            "font": ("Segoe UI", 10, "bold"),
            "border_width": 1,
            "border_color": self.border_color
        }

        #кнопка "Выбрать все"
        btn_select_all = ctk.CTkButton(buttons_frame, text="Выбрать все",
                                       fg_color=self.primary_color,
                                       hover_color=self.hover_color,
                                       command=lambda: self.set_all_filters(True),
                                       **btn_style)
        btn_select_all.pack(side=tk.LEFT, padx=(0, 5))

        #кнопка "Очистить"
        btn_clear = ctk.CTkButton(buttons_frame, text="Очистить",
                                  fg_color="#333333",
                                  hover_color="#555555",
                                  command=lambda: self.set_all_filters(False),
                                  **btn_style)
        btn_clear.pack(side=tk.LEFT)

        def on_mousewheel(event):#прокрутка колесиком мыши(опять же для удобства пользователя)
            self.filter_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.filter_canvas.bind("<Enter>", lambda e: self.filter_canvas.bind_all("<MouseWheel>", on_mousewheel))
        self.filter_canvas.bind("<Leave>", lambda e: self.filter_canvas.unbind_all("<MouseWheel>"))

    def set_all_filters(self, value): #функция устанавливает все фильтры в указанное значение (True/False)
        for question, var_dict in self.filter_vars.items():
            for var in var_dict.values():
                var.set(value)
        #обновляем текущие фильтры
        self.on_checkbox_change(None, None)

    def create_control_buttons(self, parent):#функция cоздает кнопки управления
        buttons_frame = ctk.CTkFrame(parent, fg_color="transparent")
        buttons_frame.pack(pady=(10, 20), padx=20)

        #кнопка "Применить"
        btn_apply = ctk.CTkButton(buttons_frame, text="Применить", width=140, height=45,
                                  fg_color=self.primary_color, hover_color=self.hover_color,
                                  text_color=self.text_color, font=self.button_font, corner_radius=12,
                                  border_width=1, border_color=self.border_color, command=self.apply_filters)
        btn_apply.pack(side=tk.LEFT, padx=(0, 10))

        #кнопка "Сбросить"
        btn_reset = ctk.CTkButton(buttons_frame, text="Сбросить", width=140, height=45,
                                  fg_color="#333333", hover_color="#555555", text_color=self.text_color,
                                  font=self.button_font, corner_radius=12, border_width=1,
                                  border_color="#555555", command=self.reset_filters)
        btn_reset.pack(side=tk.LEFT)

    def update_filter_options(self, event):#функция обновляет варианты фильтров при выборе вопроса
        for widget in self.filter_scrollable_frame.winfo_children():#очищаем предыдущие фильтры
            widget.destroy()
        self.current_filters = {}
        self.filter_vars = {}

        #получаем выбранные вопросы
        selected_indices = self.question_listbox.curselection()
        if not selected_indices:
            return

        #для каждого вопроса уникальные ответы(разделенные запятыми или точкой с запятой)
        for i in selected_indices:
            question = self.questions[i]
            values = sorted(set(
                val.strip()
                for response in self.df[question].dropna().astype(str)
                for val in re.split(r'[,;]', response)
                if val.strip()
            ))

            if not values:  #если нет вариантов ответа, пропускаем
                continue

            #фрейм для вопроса
            main_frame = ctk.CTkFrame(self.filter_scrollable_frame, fg_color="transparent")
            main_frame.pack(fill=tk.X, pady=6, padx=5)

            #для текста вопроса
            question_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            question_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

            #отображение текста вопроса с переносом
            label = ctk.CTkLabel(question_frame,
                                 text=question,
                                 text_color=self.text_color,
                                 font=self.base_font,
                                 anchor="w",
                                 justify="left",
                                 wraplength=200)
            label.pack(fill=tk.X, anchor="w")

            #фрейм для чекбоксов
            filter_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            filter_frame.pack(side=tk.RIGHT, fill=tk.X, expand=False)

            check_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
            check_frame.pack(fill=tk.BOTH, expand=True)

            var_dict = {}
            self.filter_vars[question] = var_dict

            #создание чекбоксов для каждого варианта ответа
            for value in values:
                str_value = str(value)
                var = tk.BooleanVar(value=False)
                #создание чекбокса с обрезанным текстом, если он слишком длинный
                cb = ctk.CTkCheckBox(check_frame, text=str_value[:30] + "..." if len(str_value) > 30 else str_value,
                                     variable=var, onvalue=True, offvalue=False,
                                     checkbox_width=16, checkbox_height=16,
                                     text_color=self.text_color, font=self.base_font,
                                     hover_color=self.hover_color, fg_color=self.primary_color)
                cb.pack(anchor="w", pady=2)
                var_dict[str_value] = var
                #привязываем обработчик изменения состояния чекбокса
                var.trace_add("write", lambda *args, v_d=var_dict, q=question: self.on_checkbox_change(v_d, q))

            #кнопки управления для этого вопроса
            btn_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
            btn_frame.pack(fill=tk.X, pady=(5, 0))

            #кнопка "Выбрать все" для текущего вопроса
            btn_select_all = ctk.CTkButton(btn_frame, text="Выбрать все", width=90, height=24,
                                           command=lambda v_dict=var_dict: [var.set(True) for var in v_dict.values()],
                                           fg_color=self.card_color, hover_color=self.hover_color,
                                           text_color=self.text_color, font=("Segoe UI", 10))
            btn_select_all.pack(side=tk.LEFT, padx=(0, 5))

            # кнопка "Очистить" для текущего вопроса
            btn_clear = ctk.CTkButton(btn_frame, text="Очистить", width=90, height=24,
                                      command=lambda v_dict=var_dict: [var.set(False) for var in v_dict.values()],
                                      fg_color=self.card_color, hover_color=self.hover_color,
                                      text_color=self.text_color, font=("Segoe UI", 10))
            btn_clear.pack(side=tk.LEFT)

            self.current_filters[question] = []

    def on_checkbox_change(self, var_dict, question):#функция обрабатывает изменение состояния чекбоксов
        if var_dict is not None and question is not None:
            #получение выбранных значений для текущего вопроса
            selected_values = [val for val, var in var_dict.items() if var.get()]
            self.current_filters[question] = selected_values

    def apply_filters(self):#функция применяет выбранные фильтры и графики строит
        try:
            filtered_df = self.df.copy()  #копируем исходные данные
            selected_indices = self.question_listbox.curselection()

            if not selected_indices:  #на случай, если не выбраны вопросы
                self.show_no_data_message("Выберите вопросы для анализа")
                return

            #применяем фильтры для каждого выбранного вопроса
            for question in [self.questions[i] for i in selected_indices]:
                selected_values = self.current_filters.get(question, [])
                if selected_values:
                    #маска для фильтрации
                    mask = filtered_df[question].astype(str).apply(
                        lambda x: any(
                            val.strip().lower() in [v.strip().lower() for v in re.split(r'[,;]', x)]
                            for val in selected_values
                        )
                    )
                    filtered_df = filtered_df[mask]  #фильтр данных

            #очищаем предыдущие графики
            for widget in self.graph_content_frame.winfo_children():
                widget.destroy()

            if filtered_df.empty:  #на случай, если после фильтрации данных нет
                self.show_no_data_message("Нет данных, соответствующих выбранным фильтрам")
                return

            #создание графиков для выбранных вопросов
            for i in selected_indices:
                question = self.questions[i]
                self.create_graph_card(filtered_df, question)

            #обновляем статус
            self.status_label.configure(
                text=f"Применено фильтров: {len([v for v in self.current_filters.values() if v])}"
            )

        except Exception as e:
            self.status_label.configure(text=f"Ошибка: {str(e)}")
            self.show_graph_error(self.graph_content_frame, str(e))

    def show_no_data_message(self, message):#фунция показывает сообщение об отстуствии данных
        for widget in self.graph_content_frame.winfo_children():
            widget.destroy()

        label = ctk.CTkLabel(
            self.graph_content_frame,
            text=message,
            text_color="#AAAAAA",
            font=("Segoe UI", 14),
            justify="center"
        )
        label.pack(expand=True, pady=200)

    def create_graph_card(self, df, question):#функция создает карточки с графиком для одного вопроса
        card = ctk.CTkFrame(
            self.graph_content_frame,
            corner_radius=12,
            fg_color=self.card_color,
            border_width=1,
            border_color=self.border_color
        )
        card.pack(fill=tk.BOTH, expand=True, padx=10, pady=10, ipadx=5, ipady=5)

        #заголовок
        title = ctk.CTkLabel(
            card,
            text=f"Вопрос: {question}",
            text_color=self.text_color,
            font=self.base_font,
            wraplength=800,
            justify="left"
        )
        title.pack(pady=(10, 5), padx=10, anchor="w")

        #отображаем график
        self.show_graph(df, question, card)

    def show_graph(self, df, question, parent_frame):#функция отображает график распределения ответов
        try:
            answers = []
            #разделяем ответы, которые могут содержать несколько вариантов через запятую/точку с запятой
            for response in df[question].dropna().astype(str):
                parts = [part.strip() for part in re.split(r'[,;]', response) if part.strip()]
                answers.extend(parts)

            if not answers:  #на случай, если нет ответов
                self.show_no_data_in_graph(parent_frame)
                return

            #считаем частоту каждого ответа
            counts = Counter(answers)
            selected_values = self.current_filters.get(question, [])

            #фильтруем только выбранные значения, если они есть
            if selected_values:
                counts = {k: v for k, v in counts.items() if k in selected_values}

            #сортируем по частоте
            sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
            labels, values = zip(*sorted_counts) if counts else ([], [])
            total_responses = sum(values) if counts else 0

            #динамически рассчитываем размер графика(чтобы он не появлялся в рандомной части поля и не был слишком маленьким/слишком большим)
            fig_width = 10
            fig_height = min(8, max(4, len(labels) * 0.5))

            #создаем фигуру
            fig, ax = plt.subplots(figsize=(fig_width, fig_height))
            fig.patch.set_facecolor(self.card_color)  # Цвет фона
            fig.subplots_adjust(left=0.35, right=0.95, top=0.92, bottom=0.08)  # Отступы

            #устанавливаем цвет фона графика
            ax.set_facecolor(self.card_color)
            for spine in ax.spines.values():
                spine.set_color(self.border_color)

            #горизонтальные столбцы
            y_pos = range(len(labels))
            bars = ax.barh(y_pos, values, color=self.primary_color, height=0.6)

            #настройка подписей
            ax.set_yticks(y_pos)
            wrapped_labels = []
            for label in labels:
                if len(label) > 25:  #переносим длинные тексты, на случай, если не влезет
                    parts = [label[i:i + 25] for i in range(0, len(label), 25)]
                    wrapped_labels.append('\n'.join(parts))
                else:
                    wrapped_labels.append(label)

            ax.set_yticklabels(
                [f"{label}\n({value})" for label, value in zip(wrapped_labels, values)],
                color=self.text_color,
                fontsize=10,
                ha='right'  #выравнивание по правому краю
            )

            #настройка отступов
            ax.tick_params(axis='y', pad=10)
            ax.tick_params(axis='x', colors=self.text_color)

            #добавляем значения справа от баров
            for bar in bars:
                width = bar.get_width()
                ax.text(
                    width + max(values) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    f'{int(width)}',
                    ha='left',
                    va='center',
                    color=self.text_color,
                    fontsize=10,
                    bbox=dict(
                        facecolor=self.card_color,
                        alpha=0.7,
                        edgecolor=self.border_color,
                        boxstyle='round,pad=0.2'
                    )
                )

            #заголовок графика
            ax.set_title("Распределение ответов", color=self.text_color,
                         fontsize=12, pad=15, weight='bold')

            #убираем лишние линии
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['bottom'].set_color(self.border_color)
            ax.spines['left'].set_visible(False)

            #контейнер для графика и аналитики
            graph_container = ctk.CTkFrame(parent_frame, fg_color="transparent")
            graph_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            #отображаем график в интерфейсе
            canvas = FigureCanvasTkAgg(fig, master=graph_container)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            plt.close(fig)

            #добавляем текст для анализа
            analysis_text = self.generate_analysis_text(labels, values, total_responses, question)
            analysis_label = ctk.CTkLabel(
                graph_container,
                text=analysis_text,
                text_color="#FFFFFF",
                font=("Segoe UI", 12),
                justify="left",
                wraplength=800
            )
            analysis_label.pack(pady=(10, 5), padx=10, anchor="w")

        except Exception as e:
            self.show_graph_error(parent_frame, str(e))

    def generate_analysis_text(self, labels, values, total_responses, question):#функция генерирует аналитический текст на основе данных графика
        if not labels or not values or total_responses == 0:
            return "Недостаточно данных для анализа"

        #основные метрики
        max_value = max(values)
        min_value = min(values)
        max_label = labels[values.index(max_value)]
        min_label = labels[values.index(min_value)]
        mean_value = np.mean(values)
        std_dev = np.std(values)

        #доля каждого ответа
        percentages = [(label, (value / total_responses) * 100) for label, value in zip(labels, values)]

        #формируем текст анализа
        analysis_lines = [
            f"Анализ ответов на вопрос: '{question[:50]}{'...' if len(question) > 50 else ''}'",
            "\nОсновные показатели:",
            f"- Наиболее популярный ответ: '{max_label}' ({max_value} ответов, {max_value / total_responses * 100:.1f}%)",
            f"- Наименее популярный ответ: '{min_label}' ({min_value} ответов, {min_value / total_responses * 100:.1f}%)",
            "\nРаспределение ответов:"
        ]

        #добавляем информацию по каждому варианту ответа
        for label, percent in percentages:
            analysis_lines.append(f"- '{label[:30]}{'...' if len(label) > 30 else ''}': {percent:.1f}%")

        #анализ равномерности распределения
        if std_dev < mean_value * 0.3:
            analysis_lines.append("\nВывод: распределение ответов относительно равномерное")
        else:
            analysis_lines.append("\nВывод: распределение ответов неравномерное, есть явные предпочтения")

        #проверка на доминирующий ответ
        if max_value > total_responses * 0.5:
            analysis_lines.append(f"Ответ '{max_label}' является доминирующим, его выбрали более половины респондентов")

        return "\n".join(analysis_lines)

    def show_no_data_in_graph(self, parent_frame):#функция показывает сообщение об отсутвии данных в карточке графика
        label = ctk.CTkLabel(
            parent_frame,
            text="Нет данных для отображения",
            text_color="#AAAAAA",
            font=("Segoe UI", 12)
        )
        label.pack()

    def show_graph_error(self, parent_frame, error_msg):#функция показывает сообщение об ошибке в карточке графика
        label = ctk.CTkLabel(
            parent_frame,
            text=f"Ошибка при построении графика: {error_msg}",
            text_color="#FF5555",
            font=("Segoe UI", 12)
        )
        label.pack()

    def reset_filters(self):#функция сбрасывает все фильтры и выборы
        self.question_listbox.selection_clear(0, tk.END)  #снимаем выбор вопросов
        #очищаем фильтры
        for widget in self.filter_scrollable_frame.winfo_children():
            widget.destroy()
        #очищаем графики
        for widget in self.graph_content_frame.winfo_children():
            widget.destroy()
        #показываем начальное сообщение
        self.content_label = ctk.CTkLabel(self.graph_content_frame,
                                          text="Выберите вопросы и нажмите 'Применить' для анализа данных",
                                          text_color=self.text_color,
                                          font=("Segoe UI", 16),
                                          justify="center")
        self.content_label.pack(expand=True)
        #обновляем статус
        self.status_label.configure(text="Все фильтры и выборы сброшены")
        self.current_filters.clear()
        self.filter_vars.clear()


if __name__ == "__main__":
    app = DataAnalyzerApp()  #создаем экземпляр приложения
    app.mainloop()  #запускаем главный цикл
