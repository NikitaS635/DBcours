import tkinter as tk
from tkinter import ttk, messagebox
import json
import csv
import pandas as pd
from tkinter import filedialog
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from models import Base, Department, Groupp, Student, Teacher, Subjectt, Grade, Gradebook, Subj_Type, Schedule

SERVER = 'BUHHOME\\SQLEXPRESS'
DATABASE = 'StrukovDBS'
connection_string = f"mssql+pyodbc://{SERVER}/{DATABASE}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"

engine = create_engine(connection_string)
Session = sessionmaker(bind=engine)
session = None

if __name__ == "__main__":
    session = Session()
    
    root = tk.Tk()
    root.title("ИС ВУЗа")
    root.geometry("850x500")

    notebook = ttk.Notebook(root)
    notebook.pack(expand=True, fill="both")

    tab = ttk.Frame(notebook)
    notebook.add(tab, text="Студенты")

    form = ttk.LabelFrame(tab, text="Добавление студента")
    form.pack(fill="x", padx=10, pady=10)

    ttk.Label(form, text="ФИО").grid(row=0, column=0, padx=5, pady=5)
    entry_name = ttk.Entry(form, width=30)
    entry_name.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(form, text="Дата рождения (ГГГГ-ММ-ДД)").grid(row=1, column=0, padx=5, pady=5)
    entry_bd = ttk.Entry(form, width=30)
    entry_bd.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(form, text="Группа").grid(row=2, column=0, padx=5, pady=5)
    combo_group = ttk.Combobox(form, state="readonly", width=28)
    combo_group.grid(row=2, column=1, padx=5, pady=5)

    group_map = {}

    frame_table = ttk.LabelFrame(tab, text="Список студентов")
    frame_table.pack(expand=True, fill="both", padx=10, pady=10)

    columns = ("id", "name", "bd", "group")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings")

    tree.heading("id", text="ID")
    tree.heading("name", text="ФИО")
    tree.heading("bd", text="Дата рождения")
    tree.heading("group", text="Группа")

    tree.column("id", width=50, anchor="center")
    tree.column("name", width=250)
    tree.column("bd", width=120, anchor="center")
    tree.column("group", width=100, anchor="center")

    tree.pack(expand=True, fill="both")

    def load_students():
        tree.delete(*tree.get_children())
        students = session.query(Student).join(Groupp).all()
        for student in students:
            bd_str = student.Student_BD.strftime("%Y-%m-%d") if student.Student_BD else ""
            tree.insert("", "end", values=(student.Student_ID, student.Student_Name, bd_str, student.group.Group_Name))

    def add_student():
        name = entry_name.get()
        bd = entry_bd.get()
        group_name = combo_group.get()

        if not name or not bd or not group_name:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        group_id = group_map[group_name]
        bd_date = datetime.strptime(bd, "%Y-%m-%d").date() if bd else None

        new_student = Student(Student_Name=name, Student_BD=bd_date, Group_ID=group_id)
        session.add(new_student)
        session.commit()
        load_students()

        entry_name.delete(0, tk.END)
        entry_bd.delete(0, tk.END)
        combo_group.set("")

    ttk.Button(form, text="Добавить", command=add_student).grid(
        row=3, column=0, columnspan=2, pady=10
    )

    tab_grades = ttk.Frame(notebook)
    notebook.add(tab_grades, text="Оценки")

    form_grade = ttk.LabelFrame(tab_grades, text="Добавление оценки")
    form_grade.pack(fill="x", padx=10, pady=10)

    ttk.Label(form_grade, text="Студент").grid(row=0, column=0, padx=5, pady=5)
    combo_student = ttk.Combobox(form_grade, state="readonly", width=28)
    combo_student.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(form_grade, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
    combo_subject = ttk.Combobox(form_grade, state="readonly", width=28)
    combo_subject.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(form_grade, text="Оценка").grid(row=2, column=0, padx=5, pady=5)
    entry_grade = ttk.Entry(form_grade, width=30)
    entry_grade.grid(row=2, column=1, padx=5, pady=5)

    def load_students_subjects():
        students = session.query(Student).all()
        student_map = {s.Student_Name: s.Student_ID for s in students}
        combo_student["values"] = list(student_map.keys())

        subjects = session.query(Subjectt).all()
        subject_map = {s.Subj_Name: s.Subj_ID for s in subjects}
        combo_subject["values"] = list(subject_map.keys())

        return student_map, subject_map

    student_map, subject_map = {}, {}

    frame_grade_table = ttk.LabelFrame(tab_grades, text="Список оценок")
    frame_grade_table.pack(expand=True, fill="both", padx=10, pady=10)

    columns_grade = ("id", "student", "subject", "grade")
    tree_grade = ttk.Treeview(frame_grade_table, columns=columns_grade, show="headings")

    tree_grade.heading("id", text="ID")
    tree_grade.heading("student", text="Студент")
    tree_grade.heading("subject", text="Предмет")
    tree_grade.heading("grade", text="Оценка")

    tree_grade.column("id", width=50, anchor="center")
    tree_grade.column("student", width=200)
    tree_grade.column("subject", width=150)
    tree_grade.column("grade", width=80, anchor="center")

    tree_grade.pack(expand=True, fill="both")

    def load_grades():
        tree_grade.delete(*tree_grade.get_children())
        grades = session.query(Grade).join(Student).join(Subjectt).all()
        for grade in grades:
            tree_grade.insert("", "end", values=(
            grade.Grade_ID, grade.student.Student_Name, grade.subject.Subj_Name, grade.Grade_Number))


    def add_grade():
        student_name = combo_student.get()
        subject_name = combo_subject.get()
        grade_value = entry_grade.get()

        if not student_name or not subject_name or not grade_value:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        try:
            grade_value = int(grade_value)
        except ValueError:
            messagebox.showerror("Ошибка", "Оценка должна быть числом")
            return

        student_id = student_map[student_name]
        subject_id = subject_map[subject_name]

        new_grade = Grade(Grade_Number=grade_value, Student_ID=student_id, Subj_ID=subject_id, Teacher_ID=1)
        session.add(new_grade)
        session.commit()
        load_grades()

        combo_student.set("")
        combo_subject.set("")
        entry_grade.delete(0, tk.END)


    ttk.Button(form_grade, text="Добавить оценку", command=add_grade).grid(
        row=3, column=0, columnspan=2, pady=10
    )

    tab_gradebook = ttk.Frame(notebook)
    notebook.add(tab_gradebook, text="Зачетка")

    form_book = ttk.LabelFrame(tab_gradebook, text="Добавление записи в зачетку")
    form_book.pack(fill="x", padx=10, pady=10)

    ttk.Label(form_book, text="Студент").grid(row=0, column=0, padx=5, pady=5)
    combo_student_book = ttk.Combobox(form_book, state="readonly", width=28)
    combo_student_book.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(form_book, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
    combo_subject_book = ttk.Combobox(form_book, state="readonly", width=28)
    combo_subject_book.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(form_book, text="Преподаватель").grid(row=2, column=0, padx=5, pady=5)
    combo_teacher_book = ttk.Combobox(form_book, state="readonly", width=28)
    combo_teacher_book.grid(row=2, column=1, padx=5, pady=5)

    ttk.Label(form_book, text="Оценка").grid(row=3, column=0, padx=5, pady=5)
    entry_grade_book = ttk.Entry(form_book, width=30)
    entry_grade_book.grid(row=3, column=1, padx=5, pady=5)

    def load_students_subjects_teachers():
        students = session.query(Student).all()
        student_map_book = {s.Student_Name: s.Student_ID for s in students}
        combo_student_book["values"] = list(student_map_book.keys())

        subjects = session.query(Subjectt).all()
        subject_map_book = {s.Subj_Name: s.Subj_ID for s in subjects}
        combo_subject_book["values"] = list(subject_map_book.keys())

        teachers = session.query(Teacher).all()
        teacher_map_book = {t.Teacher_Name: t.Teacher_ID for t in teachers}
        combo_teacher_book["values"] = list(teacher_map_book.keys())

        return student_map_book, subject_map_book, teacher_map_book

    student_map_book, subject_map_book, teacher_map_book = {}, {}, {}

    frame_book_table = ttk.LabelFrame(tab_gradebook, text="Зачетка")
    frame_book_table.pack(expand=True, fill="both", padx=10, pady=10)

    columns_book = ("id", "student", "subject", "teacher", "grade")
    tree_book = ttk.Treeview(frame_book_table, columns=columns_book, show="headings")

    tree_book.heading("id", text="ID")
    tree_book.heading("student", text="Студент")
    tree_book.heading("subject", text="Предмет")
    tree_book.heading("teacher", text="Преподаватель")
    tree_book.heading("grade", text="Оценка")

    tree_book.column("id", width=50, anchor="center")
    tree_book.column("student", width=200)
    tree_book.column("subject", width=150)
    tree_book.column("teacher", width=150)
    tree_book.column("grade", width=80, anchor="center")

    tree_book.pack(expand=True, fill="both")

    def filter_book_by_student(event=None):
        selected_student = combo_student_filter.get()
        tree_book.delete(*tree_book.get_children())

        query = session.query(Gradebook).join(Student).join(Subjectt).join(Teacher)
        if selected_student:
            query = query.filter(Student.Student_Name == selected_student)

        gradebooks = query.all()
        for gb in gradebooks:
            tree_book.insert("", "end", values=(
            gb.Book_ID, gb.student.Student_Name, gb.subject.Subj_Name, gb.teacher.Teacher_Name, gb.Book_Grade))

    filter_frame = ttk.Frame(tab_gradebook)
    filter_frame.pack(fill="x", padx=10, pady=5)
    ttk.Label(filter_frame, text="Показать зачетку студента:").pack(side="left", padx=5)
    combo_student_filter = ttk.Combobox(filter_frame, state="readonly", width=28)
    combo_student_filter.pack(side="left", padx=5)
    combo_student_filter.bind("<<ComboboxSelected>>", filter_book_by_student)

    def add_gradebook_entry():
        student_name = combo_student_book.get()
        subject_name = combo_subject_book.get()
        teacher_name = combo_teacher_book.get()
        grade_value = entry_grade_book.get()

        if not student_name or not subject_name or not teacher_name or not grade_value:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        try:
            grade_value = int(grade_value)
        except ValueError:
            messagebox.showerror("Ошибка", "Оценка должна быть числом")
            return

        student_id = student_map_book[student_name]
        subject_id = subject_map_book[subject_name]
        teacher_id = teacher_map_book[teacher_name]

        new_gradebook = Gradebook(Book_Grade=grade_value, Student_ID=student_id, Subj_ID=subject_id, Teacher_ID=teacher_id)
        session.add(new_gradebook)
        session.commit()
        filter_book_by_student()

        combo_student_book.set("")
        combo_subject_book.set("")
        combo_teacher_book.set("")
        entry_grade_book.delete(0, tk.END)


    ttk.Button(form_book, text="Добавить в зачетку", command=add_gradebook_entry).grid(
        row=4, column=0, columnspan=2, pady=10
    )

    tab_schedule = ttk.Frame(notebook)
    notebook.add(tab_schedule, text="Расписание")

    form_schedule = ttk.LabelFrame(tab_schedule, text="Добавление записи в расписание")
    form_schedule.pack(fill="x", padx=10, pady=10)

    ttk.Label(form_schedule, text="Группа").grid(row=0, column=0, padx=5, pady=5)
    combo_group_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
    combo_group_schedule.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(form_schedule, text="Предмет").grid(row=1, column=0, padx=5, pady=5)
    combo_subject_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
    combo_subject_schedule.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(form_schedule, text="Тип занятия").grid(row=2, column=0, padx=5, pady=5)
    combo_type_schedule = ttk.Combobox(form_schedule, state="readonly", width=28)
    combo_type_schedule.grid(row=2, column=1, padx=5, pady=5)

    ttk.Label(form_schedule, text="Дата (ГГГГ-ММ-ДД)").grid(row=3, column=0, padx=5, pady=5)
    entry_date_schedule = ttk.Entry(form_schedule, width=30)
    entry_date_schedule.grid(row=3, column=1, padx=5, pady=5)

    ttk.Label(form_schedule, text="Время (HH:MM)").grid(row=4, column=0, padx=5, pady=5)
    entry_time_schedule = ttk.Entry(form_schedule, width=30)
    entry_time_schedule.grid(row=4, column=1, padx=5, pady=5)

    def load_groups_subjects_types():
        groups = session.query(Groupp).all()
        group_map_schedule = {g.Group_Name: g.Group_ID for g in groups}
        combo_group_schedule["values"] = list(group_map_schedule.keys())

        subjects = session.query(Subjectt).all()
        subject_map_schedule = {s.Subj_Name: s.Subj_ID for s in subjects}
        combo_subject_schedule["values"] = list(subject_map_schedule.keys())

        types = session.query(Subj_Type).all()
        type_map_schedule = {t.Typ_Name: t.Typ_ID for t in types}
        combo_type_schedule["values"] = list(type_map_schedule.keys())

        return group_map_schedule, subject_map_schedule, type_map_schedule

    group_map_schedule, subject_map_schedule, type_map_schedule = {}, {}, {}

    frame_schedule_table = ttk.LabelFrame(tab_schedule, text="Расписание")
    frame_schedule_table.pack(expand=True, fill="both", padx=10, pady=10)

    columns_schedule = ("id", "group", "subject", "type", "date", "time")
    tree_schedule = ttk.Treeview(frame_schedule_table, columns=columns_schedule, show="headings")

    tree_schedule.heading("id", text="ID")
    tree_schedule.heading("group", text="Группа")
    tree_schedule.heading("subject", text="Предмет")
    tree_schedule.heading("type", text="Тип занятия")
    tree_schedule.heading("date", text="Дата")
    tree_schedule.heading("time", text="Время")

    tree_schedule.column("id", width=50, anchor="center")
    tree_schedule.column("group", width=150)
    tree_schedule.column("subject", width=150)
    tree_schedule.column("type", width=150)
    tree_schedule.column("date", width=100, anchor="center")
    tree_schedule.column("time", width=80, anchor="center")

    tree_schedule.pack(expand=True, fill="both")

    filter_frame_schedule = ttk.Frame(tab_schedule)
    filter_frame_schedule.pack(fill="x", padx=10, pady=5)

    ttk.Label(filter_frame_schedule, text="Фильтр по группе:").pack(side="left", padx=5)
    combo_group_filter = ttk.Combobox(filter_frame_schedule, state="readonly", width=20)
    combo_group_filter.pack(side="left", padx=5)
    combo_group_filter.bind("<<ComboboxSelected>>", lambda e: load_schedule())

    ttk.Label(filter_frame_schedule, text="Фильтр по дате:").pack(side="left", padx=5)
    entry_date_filter = ttk.Entry(filter_frame_schedule, width=12)
    entry_date_filter.pack(side="left", padx=5)
    entry_date_filter.bind("<Return>", lambda e: load_schedule())

    def load_schedule():
        tree_schedule.delete(*tree_schedule.get_children())

        query = session.query(Schedule).join(Groupp).join(Subjectt).join(Subj_Type)

        group_selected = combo_group_filter.get()
        date_selected = entry_date_filter.get()

        if group_selected:
            query = query.filter(Groupp.Group_Name == group_selected)
        if date_selected:
            date_obj = datetime.strptime(date_selected, "%Y-%m-%d").date()
            query = query.filter(Schedule.Sch_Day == date_obj)

        schedules = query.all()
        for sch in schedules:
            sch_day_str = sch.Sch_Day.strftime("%Y-%m-%d") if sch.Sch_Day else ""
            sch_time_str = str(sch.Sch_Time) if sch.Sch_Time else ""
            tree_schedule.insert("", "end", values=(
            sch.Sch_ID, sch.group.Group_Name, sch.subject.Subj_Name, sch.subj_type.Typ_Name, sch_day_str, sch_time_str))


    def add_schedule_entry():
        group_name = combo_group_schedule.get()
        subj_name = combo_subject_schedule.get()
        type_name = combo_type_schedule.get()
        sch_day = entry_date_schedule.get()
        sch_time = entry_time_schedule.get()

        if not group_name or not subj_name or not type_name or not sch_day or not sch_time:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        group_id = group_map_schedule[group_name]
        subj_id = subject_map_schedule[subj_name]
        type_id = type_map_schedule[type_name]

        day_obj = datetime.strptime(sch_day, "%Y-%m-%d").date() if sch_day else None
        time_obj = datetime.strptime(sch_time, "%H:%M").time() if sch_time else None

        new_schedule = Schedule(Sch_Day=day_obj, Sch_Time=time_obj, Subj_ID=subj_id, Group_ID=group_id, Typ_ID=type_id)
        session.add(new_schedule)
        session.commit()
        load_schedule()

        combo_group_schedule.set("")
        combo_subject_schedule.set("")
        combo_type_schedule.set("")
        entry_date_schedule.delete(0, tk.END)
        entry_time_schedule.delete(0, tk.END)


    ttk.Button(form_schedule, text="Добавить запись", command=add_schedule_entry).grid(
        row=5, column=0, columnspan=2, pady=10
    )

    def export_csv(data, columns, filename):
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(data)

    def export_json(data, filename):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def export_excel(data, columns, filename):
        df = pd.DataFrame(data, columns=columns)
        df.to_excel(filename, index=False)

    def export_table(tree, table_name):
        rows = [tree.item(i)["values"] for i in tree.get_children()]
        if not rows:
            messagebox.showinfo("Инфо", "Нет данных для экспорта")
            return

        # Запрос имени файла
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("CSV файл", "*.csv"),
                ("JSON файл", "*.json"),
                ("Excel файл", "*.xlsx")
            ],
            initialfile=table_name
        )
        if not file_path:
            return

        ext = file_path.split(".")[-1].lower()
        columns = [tree.heading(c)["text"] for c in tree["columns"]]

        if ext == "csv":
            export_csv(rows, columns, file_path)
        elif ext == "json":
            data = [dict(zip(columns, r)) for r in rows]
            export_json(data, file_path)
        elif ext == "xlsx":
            export_excel(rows, columns, file_path)

        messagebox.showinfo("Готово", f"Таблица '{table_name}' экспортирована!")

    tab_export = ttk.Frame(notebook)
    notebook.add(tab_export, text="Выгрузка")

    ttk.Label(tab_export, text="Выберите таблицу для экспорта:").pack(pady=5)

    ttk.Button(tab_export, text="Экспорт Студенты", command=lambda: export_table(tree, "Студенты")).pack(pady=5)
    ttk.Button(tab_export, text="Экспорт Оценки", command=lambda: export_table(tree_grade, "Оценки")).pack(pady=5)
    ttk.Button(tab_export, text="Экспорт Зачетка", command=lambda: export_table(tree_book, "Зачетка")).pack(pady=5)
    ttk.Button(tab_export, text="Экспорт Расписание", command=lambda: export_table(tree_schedule, "Расписание")).pack(
        pady=5)

    def initialize_data():
        global group_map, student_map, subject_map
        global student_map_book, subject_map_book, teacher_map_book
        global group_map_schedule, subject_map_schedule, type_map_schedule
        
        groups = session.query(Groupp).all()
        group_map.clear()
        group_map.update({g.Group_Name: g.Group_ID for g in groups})
        combo_group["values"] = list(group_map.keys())
        
        student_map.clear()
        subject_map.clear()
        temp_student_map, temp_subject_map = load_students_subjects()
        student_map.update(temp_student_map)
        subject_map.update(temp_subject_map)
        
        student_map_book.clear()
        subject_map_book.clear()
        teacher_map_book.clear()
        temp_smb, temp_sjb, temp_tmb = load_students_subjects_teachers()
        student_map_book.update(temp_smb)
        subject_map_book.update(temp_sjb)
        teacher_map_book.update(temp_tmb)
        combo_student_filter["values"] = list(student_map_book.keys())
        
        group_map_schedule.clear()
        subject_map_schedule.clear()
        type_map_schedule.clear()
        temp_gms, temp_sms, temp_tms = load_groups_subjects_types()
        group_map_schedule.update(temp_gms)
        subject_map_schedule.update(temp_sms)
        type_map_schedule.update(temp_tms)
        combo_group_filter["values"] = list(group_map_schedule.keys())
        
        load_students()
        load_grades()
        filter_book_by_student()
        load_schedule()

    initialize_data()

    def on_closing():
        session.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


