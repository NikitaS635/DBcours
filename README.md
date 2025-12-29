# Инструкция по миграциям базы данных

## Создание миграции с тестовыми данными



```bash
python create_migration.py
```

Этот скрипт автоматически:
- ✅ Создаст миграцию через Alembic
- ✅ Добавит код для создания всех таблиц
- ✅ Добавит код для заполнения тестовыми данными
- ✅ Настроит функцию downgrade для отката



---

## Применение миграции

Выполните команду:
```bash
alembic upgrade head
```

Эта команда:
- Создаст все таблицы в базе данных SQL Server
- Заполнит базу тестовыми данными
- Запишет информацию о примененной миграции в таблицу `alembic_version`

---

## Проверка результата

После применения миграции:

1. Откройте SQL Server Management Studio (SSMS)
2. Подключитесь к базе данных `StrukovDBS`
3. Проверьте, что все таблицы созданы:
   - Department
   - Groupp
   - Student
   - Teacher
   - Subjectt
   - Grade
   - Gradebook
   - Subj_Type
   - Schedule

4. Проверьте наличие данных:
   ```sql
   SELECT * FROM Department;
   SELECT * FROM Student;
   SELECT * FROM Teacher;
   -- и т.д.
   ```

---
