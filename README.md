# ☕ Coffee Journal for Home Assistant

Кастомная интеграция для Home Assistant, позволяющая вести журнал приготовления кофе прямо на дашборде. Сохраняйте рецепты, рассчитывайте пропорции и просматривайте историю всех приготовленных напитков.

![Coffee Journal](https://img.shields.io/badge/Home_Assistant-Custom_Integration-blue?logo=homeassistant)
![License](https://img.shields.io/badge/License-Apache_2.0-green)
![Version](https://img.shields.io/badge/Version-1.0.0-orange)

Создано с использованием AI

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
4. Добавьте URL вашего репозитория: `https://github.com/shaman1641/Coffe_Journal_HASSIO`
5. Выберите категорию **Integration**
6. Найдите **Coffee Journal** в списке и нажмите **Install**
7. Перезагрузите Home Assistant
8. Установите интеграцию в меню интеграций

### Вручную

1. Скопируйте папку `coffee_journal` в `/config/custom_components/`
2. Добавьте в `configuration.yaml`:

    coffee_journal:

    sensor:
      - platform: file
        name: Coffee Journal
        file_path: /config/coffee_journal.md

3. Перезагрузите Home Assistant

## ⚙️ Конфигурация

Интеграция автоматически создаёт следующие помощники (helpers):

| Entity ID | Тип | Описание |
|-----------|-----|----------|
| `input_text.coffee_bean` | Текст | Название зерна |
| `input_select.coffee_method` | Список | Способ приготовления |
| `input_text.coffee_grind` | Текст | Помол |
| `input_number.coffee_water` | Число | Количество воды (г) |
| `input_number.coffee_beans` | Число | Количество зерна (г) |
| `input_text.coffee_comment` | Текст | Комментарий |
| `input_text.coffee_last_recipe` | Текст | Последний рецепт (для дашборда) |
| `sensor.coffee_journal` | Сенсор | Полный журнал |

## 🚀 Использование

### Через дашборд

1. Откройте дашборд **Coffee Journal** в боковом меню
2. Заполните поля: название зерна, способ приготовления, помол, количество воды и зерна
3. Добавьте комментарий (опционально)
4. Нажмите кнопку **Save Recipe**
5. Рецепт автоматически сохранится в журнал, а поля очистятся

### Через сервис

Вызовите сервис `coffee_journal.save_recipe` из автоматизации или скрипта:

    service: coffee_journal.save_recipe
    data:
      bean: "Ethiopia Yirgacheffe"
      method: "V60"
      grind: "Medium-Fine"
      water: 250
      beans: 15
      comment: "Отличные фруктовые ноты"

### Параметры сервиса

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `bean` | string | ✅ | Название зерна |
| `method` | string | ✅ | Способ приготовления |
| `grind` | string | ✅ | Описание помола |
| `water` | number | ✅ | Количество воды в граммах (0–1000) |
| `beans` | number | ✅ | Количество зерна в граммах (0–100) |
| `comment` | string | ❌ | Дополнительный комментарий |

## 📁 Структура файлов

После установки в папке `/config/` появится файл `coffee_journal.md` — это ваш вечный журнал рецептов в формате Markdown. Вы можете открыть его через любой файловый менеджер (Samba, File Editor, Studio Code Server) и использовать вне Home Assistant.

## 🛠 Устранение неполадок

### Дашборд не появился
- Полностью перезагрузите Home Assistant (не только YAML)
- Проверьте **Настройки → Дашборды** — там должен быть "Coffee Journal"

### Ошибка `python_script`
- Интеграция не использует `python_script`, убедитесь, что эта строка удалена из `configuration.yaml`

### Сенсор не обновляется
- Добавьте автоматизацию на обновление `sensor.coffee_journal` после вызова сервиса

## 📝 Лицензия

Этот проект распространяется под лицензией [Apache 2.0](LICENSE).

## 🤝 Благодарности

- [Home Assistant](https://www.home-assistant.io/) — платформа умного дома
- Сообщество HACS за поддержку кастомных интеграций

---

**Приятного кофе! ☕**
