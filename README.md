# ☕ Coffee Journal for Home Assistant
Журнал для сохранения рецептов кофе в HomeAsistant

Созданно с использованием AI

Кастомная интеграция для Home Assistant, позволяющая вести журнал приготовления кофе прямо на дашборде. Сохраняйте рецепты, рассчитывайте пропорции и просматривайте историю всех приготовленных напитков.

![Coffee Journal](https://img.shields.io/badge/Home_Assistant-Custom_Integration-blue?logo=homeassistant)
![License](https://img.shields.io/badge/License-Apache_2.0-green)
![Version](https://img.shields.io/badge/Version-1.0.0-orange)

## ✨ Возможности

- 📝 **Форма ввода** на дашборде для быстрого сохранения рецепта
- 🧮 **Автоматический расчёт пропорции** (вода : зерно)
- 📖 **Полный журнал** всех рецептов в Markdown-формате
- 🏷️ **Выбор способа приготовления** из списка (V60, Эспрессо, Аэропресс и др.)
- 💬 **Комментарии** к каждому рецепту
- 🤖 **Сервис** `coffee_journal.save_recipe` для автоматизаций
- 📊 **Сенсор** с содержимым журнала для использования в дашбордах

## 📦 Установка

### Через HACS (рекомендуется)

1. Убедитесь, что [HACS](https://hacs.xyz/) установлен
2. Перейдите в **HACS → Интеграции**
3. Нажмите **⋮ → Custom repositories**
4. Добавьте URL вашего репозитория: `https://github.com/ВАШ_НИК/coffee_journal`
5. Выберите категорию **Integration**
6. Найдите **Coffee Journal** в списке и нажмите **Install**
7. Перезагрузите Home Assistant

### Вручную

1. Скопируйте папку `coffee_journal` в `/config/custom_components/`
2. Добавьте в `configuration.yaml`:

```yaml
coffee_journal:

sensor:
  - platform: file
    name: Coffee Journal
    file_path: /config/coffee_journal.md