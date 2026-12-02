# Схема данных

```mermaid
erDiagram
    OWNERS ||--o{ PETS : "владеет"
    PETS ||--o{ APPOINTMENTS : "записан на"
    EMPLOYEES ||--o{ APPOINTMENTS : "ведёт приём"
    PETS ||--o{ MEDICAL_RECORDS : "имеет"
    EMPLOYEES ||--o{ MEDICAL_RECORDS : "заполняет"
    APPOINTMENTS ||--o{ MEDICAL_RECORDS : "по итогам"
    SUPPLIES ||--o{ SUPPLY_MOVEMENTS : "движение"
    EMPLOYEES ||--o{ PAYROLLS : "получает"

    OWNERS {
        int id PK
        string full_name
        string phone
        string address
    }

    PETS {
        int id PK
        string name
        string species
        string breed
        date birth_date
        int owner_id FK
    }

    EMPLOYEES {
        int id PK
        string full_name
        string position
        string specialization
        date hire_date
        float base_salary
    }

    APPOINTMENTS {
        int id PK
        int pet_id FK
        int employee_id FK
        datetime scheduled_at
        string status
        string comment
    }

    MEDICAL_RECORDS {
        int id PK
        int pet_id FK
        int employee_id FK
        int appointment_id FK
        date visit_date
        string diagnosis
        string treatment
        string notes
    }

    SUPPLIES {
        int id PK
        string name
        string unit
        float quantity
        float min_quantity
        float price
    }

    SUPPLY_MOVEMENTS {
        int id PK
        int supply_id FK
        string movement_type
        float quantity
        datetime moved_at
        string comment
    }

    PAYROLLS {
        int id PK
        int employee_id FK
        string period
        float base_salary
        float bonus
        float deduction
        float total
        datetime paid_at
    }
```

## Связи

- у владельца может быть несколько питомцев;
- питомец записывается на приёмы, на каждом приёме указан сотрудник;
- по итогам приёма в карту питомца добавляется медицинская запись;
- каждая позиция склада имеет историю движений (приход и расход);
- сотруднику за период начисляется зарплата (оклад + премия − удержания).
