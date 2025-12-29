import subprocess
import os
import re
from pathlib import Path

def create_migration_with_test_data():
    print("Создание миграции...")
    
    result = subprocess.run(
        ["alembic", "revision", "--autogenerate", "-m", "Initial migration with test data"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print("Ошибка при создании миграции:")
        print(result.stderr)
        return False
    
    print("Миграция создана успешно!")
    
    versions_dir = Path("alembic/versions")
    migration_files = sorted(versions_dir.glob("*.py"), key=os.path.getmtime, reverse=True)
    
    if not migration_files:
        print("Ошибка: файл миграции не найден")
        return False
    
    migration_file = migration_files[0]
    print(f"Найден файл миграции: {migration_file.name}")
    
    with open(migration_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    test_data_code = '''
    bind = op.get_bind()
    from datetime import date, time
    
    bind.execute(sa.text("INSERT INTO Department (Dep_Name) VALUES ('Информационные технологии')"))
    bind.execute(sa.text("INSERT INTO Department (Dep_Name) VALUES ('Экономика')"))
    bind.execute(sa.text("INSERT INTO Department (Dep_Name) VALUES ('Юриспруденция')"))
    
    bind.execute(sa.text("INSERT INTO Groupp (Group_Name, Dep_ID) VALUES ('ИТ-21', 1)"))
    bind.execute(sa.text("INSERT INTO Groupp (Group_Name, Dep_ID) VALUES ('ИТ-22', 1)"))
    bind.execute(sa.text("INSERT INTO Groupp (Group_Name, Dep_ID) VALUES ('ЭК-21', 2)"))
    
    bind.execute(sa.text("INSERT INTO Student (Student_Name, Student_BD, Group_ID) VALUES ('Иванов Иван Иванович', '2000-01-15', 1)"))
    bind.execute(sa.text("INSERT INTO Student (Student_Name, Student_BD, Group_ID) VALUES ('Петров Петр Петрович', '2000-03-20', 1)"))
    bind.execute(sa.text("INSERT INTO Student (Student_Name, Student_BD, Group_ID) VALUES ('Сидоров Сидор Сидорович', '2001-05-10', 2)"))
    bind.execute(sa.text("INSERT INTO Student (Student_Name, Student_BD, Group_ID) VALUES ('Козлова Анна Сергеевна', '2000-07-25', 2)"))
    bind.execute(sa.text("INSERT INTO Student (Student_Name, Student_BD, Group_ID) VALUES ('Смирнов Алексей Дмитриевич', '2001-09-05', 3)"))
    
    bind.execute(sa.text("INSERT INTO Teacher (Teacher_Name, Teacher_Exp, Dep_ID) VALUES ('Профессор Математики', 15, 1)"))
    bind.execute(sa.text("INSERT INTO Teacher (Teacher_Name, Teacher_Exp, Dep_ID) VALUES ('Доцент Программирования', 10, 1)"))
    bind.execute(sa.text("INSERT INTO Teacher (Teacher_Name, Teacher_Exp, Dep_ID) VALUES ('Профессор Экономики', 20, 2)"))
    
    bind.execute(sa.text("INSERT INTO Subjectt (Subj_Name) VALUES ('Математика')"))
    bind.execute(sa.text("INSERT INTO Subjectt (Subj_Name) VALUES ('Программирование')"))
    bind.execute(sa.text("INSERT INTO Subjectt (Subj_Name) VALUES ('Базы данных')"))
    bind.execute(sa.text("INSERT INTO Subjectt (Subj_Name) VALUES ('Экономика')"))
    
    bind.execute(sa.text("INSERT INTO Subj_Type (Typ_Name) VALUES ('Лекция')"))
    bind.execute(sa.text("INSERT INTO Subj_Type (Typ_Name) VALUES ('Практика')"))
    bind.execute(sa.text("INSERT INTO Subj_Type (Typ_Name) VALUES ('Лабораторная')"))
    
    bind.execute(sa.text("INSERT INTO Grade (Grade_Number, Grade_Date, Student_ID, Subj_ID, Teacher_ID) VALUES (5, '2024-01-10', 1, 1, 1)"))
    bind.execute(sa.text("INSERT INTO Grade (Grade_Number, Grade_Date, Student_ID, Subj_ID, Teacher_ID) VALUES (4, '2024-01-12', 1, 2, 2)"))
    bind.execute(sa.text("INSERT INTO Grade (Grade_Number, Grade_Date, Student_ID, Subj_ID, Teacher_ID) VALUES (5, '2024-01-15', 2, 1, 1)"))
    bind.execute(sa.text("INSERT INTO Grade (Grade_Number, Grade_Date, Student_ID, Subj_ID, Teacher_ID) VALUES (3, '2024-01-18', 2, 2, 2)"))
    bind.execute(sa.text("INSERT INTO Grade (Grade_Number, Grade_Date, Student_ID, Subj_ID, Teacher_ID) VALUES (4, '2024-01-20', 3, 3, 2)"))
    
    bind.execute(sa.text("INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID) VALUES (5, 1, 1, 1)"))
    bind.execute(sa.text("INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID) VALUES (4, 1, 2, 2)"))
    bind.execute(sa.text("INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID) VALUES (5, 2, 1, 1)"))
    bind.execute(sa.text("INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID) VALUES (3, 2, 2, 2)"))
    bind.execute(sa.text("INSERT INTO Gradebook (Book_Grade, Student_ID, Subj_ID, Teacher_ID) VALUES (4, 3, 3, 2)"))
    
    bind.execute(sa.text("INSERT INTO Schedule (Sch_Day, Sch_Time, Subj_ID, Group_ID, Typ_ID) VALUES ('2024-01-15', '09:00:00', 1, 1, 1)"))
    bind.execute(sa.text("INSERT INTO Schedule (Sch_Day, Sch_Time, Subj_ID, Group_ID, Typ_ID) VALUES ('2024-01-15', '11:00:00', 2, 1, 2)"))
    bind.execute(sa.text("INSERT INTO Schedule (Sch_Day, Sch_Time, Subj_ID, Group_ID, Typ_ID) VALUES ('2024-01-16', '09:00:00', 3, 2, 3)"))
    bind.execute(sa.text("INSERT INTO Schedule (Sch_Day, Sch_Time, Subj_ID, Group_ID, Typ_ID) VALUES ('2024-01-17', '13:00:00', 4, 3, 1)"))
'''
    
    downgrade_code = '''
    bind = op.get_bind()
    bind.execute(sa.text("DELETE FROM Schedule"))
    bind.execute(sa.text("DELETE FROM Gradebook"))
    bind.execute(sa.text("DELETE FROM Grade"))
    bind.execute(sa.text("DELETE FROM Subj_Type"))
    bind.execute(sa.text("DELETE FROM Subjectt"))
    bind.execute(sa.text("DELETE FROM Teacher"))
    bind.execute(sa.text("DELETE FROM Student"))
    bind.execute(sa.text("DELETE FROM Groupp"))
    bind.execute(sa.text("DELETE FROM Department"))
'''
    
    upgrade_pattern = r'(def upgrade\(\) -> None:.*?)(\n\ndef downgrade)'
    match = re.search(upgrade_pattern, content, re.DOTALL)
    
    if match:
        upgrade_body = match.group(1)
        upgrade_body = re.sub(r'\n    pass\n$', '', upgrade_body, flags=re.MULTILINE)
        new_upgrade = upgrade_body + test_data_code + match.group(2)
        content = content.replace(match.group(0), new_upgrade)
    else:
        print("Ошибка: не удалось найти функцию upgrade()")
        return False
    
    downgrade_pattern = r'(def downgrade\(\) -> None:.*?)(\n\n|\n$)'
    match = re.search(downgrade_pattern, content, re.DOTALL | re.MULTILINE)
    
    if match:
        downgrade_body = match.group(1)
        downgrade_body = re.sub(r'\n    pass\n$', '', downgrade_body, flags=re.MULTILINE)
        new_downgrade = downgrade_body + downgrade_code + match.group(2)
        content = content.replace(match.group(0), new_downgrade)
    else:
        downgrade_pattern2 = r'(def downgrade\(\) -> None:.*?)(\n)'
        match2 = re.search(downgrade_pattern2, content, re.DOTALL)
        if match2:
            downgrade_body = match2.group(1)
            downgrade_body = re.sub(r'\n    pass\n$', '', downgrade_body, flags=re.MULTILINE)
            new_downgrade = downgrade_body + downgrade_code + match2.group(2)
            content = content.replace(match2.group(0), new_downgrade)
    
    with open(migration_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Тестовые данные добавлены в {migration_file.name}")
    print("\nВыполните: alembic upgrade head")
    
    return True

if __name__ == "__main__":
    try:
        create_migration_with_test_data()
    except Exception as e:
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()

