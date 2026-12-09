import random
import json
import os
SAVE_FILE = "save.json"
#Загрузка словаря
try:
    with open("words.txt", "r", encoding="utf-8") as f:
        word_bank = []
        for line in f:
            line = line.strip()
            if not line or ":" not in line:
                continue
            category, word = line.split(":", 1)
            category = category.strip()
            word = word.strip().lower()
            if category and word:
                word_bank.append((category, word))
except FileNotFoundError:
    print("Ошибка: файл words.txt не найден!")
    exit()
if not word_bank:
    print("Ошибка: словарь пуст или имеет неверный формат!")
    exit()
#Картинки виселицы
pics = [
    "  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========",
]
#Работа с файлом сохранения
def save_game(state):
    """Сохраняет состояние партии в save.json."""
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"Не удалось сохранить прогресс: {e}")

def load_saved_game():
    """Загружает сохранённую партию. Возвращает dict или None."""
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
        required = {"category", "word", "mask", "guessed",
                    "errors", "max_errors", "hint_used"}
        if not required.issubset(state.keys()):
            return None
        return state
    except (json.JSONDecodeError, OSError):
        return None

def delete_save():
    """Удаляет файл сохранения (после завершения партии)."""
    if os.path.exists(SAVE_FILE):
        try:
            os.remove(SAVE_FILE)
        except OSError:
            pass
#Выбор уровня сложности
def choose_level():
    """Запрашивает уровень, возвращает лимит ошибок."""
    print("Уровни сложности:")
    print("  1 — Лёгкий  (10 попыток)")
    print("  2 — Средний (7 попыток)")
    print("  3 — Сложный (5 попыток)")
    while True:
        choice = input("Выберите уровень сложности (1/2/3): ").strip()
        if choice == "1": return 10
        elif choice == "2": return 7
        elif choice == "3": return 5
        else: print("Введите 1, 2 или 3!")
#Партия
def play_round(max_errors, saved_state=None):
    """
    Проводит одну партию.
    Если передан saved_state — восстанавливает партию с сохранённого места.
    """
    if saved_state:
        category = saved_state["category"]
        word = saved_state["word"]
        mask = saved_state["mask"]
        guessed = saved_state["guessed"]
        errors = saved_state["errors"]
        hint_used = saved_state["hint_used"]
        max_errors = saved_state["max_errors"]
        print("\n↩ Партия восстановлена из сохранения.")
        print(f"  Уровень (лимит ошибок): {max_errors}")
        print(f"  Ошибок уже набрано: {errors}")
    else:
        category, word = random.choice(word_bank)
        mask = ["*"] * len(word)
        guessed = []
        errors = 0
        hint_used = False
        print("\n Вы можете вводить одну букву или слово целиком.")
        print("Угадаете слово целиком — победа, а если не угадаете , то счётчик ошибок увеличится на 1.")
    while "*" in mask and errors < max_errors:
        # Автосохранение перед ходом
        save_game({
            "category": category,
            "word": word,
            "mask": mask,
            "guessed": guessed,
            "errors": errors,
            "max_errors": max_errors,
            "hint_used": hint_used,
        })
        #Отображение состояния
        stage = int(errors / max_errors * (len(pics) - 1))
        print("\n" + pics[stage])
        print("\nСлово:  " + " ".join(mask))
        print("Ошибки: " + str(errors) + "/" + str(max_errors))
        if guessed: print("Буквы:  " + ", ".join(sorted(guessed)))
        if hint_used:print("Категория (подсказка): " + category)

        hint_available = (errors > max_errors / 2) and not hint_used
        if hint_available: prompt = '\nВведите букву, слово или "подсказка": '
        else: prompt = "\nВведите букву или слово: "
        guess = input(prompt).lower().strip()
        # 1.Пустой ввод
        if not guess:
            print("Введите букву или слово!")
            continue
        # 2.Подсказка
        if guess in ("подсказка", "?"):
            if hint_used: print("Подсказка уже была использована в этой партии.")
            elif not hint_available: print(f"Подсказка станет доступна, когда ошибок будет больше "
                      f"{max_errors / 2:.1f}.")
            else:
                hint_used = True
                print(f" Подсказка: категория — «{category}»")
            continue
        # 3.Только буквы
        if not guess.isalpha():
            print("Можно вводить только буквы!")
            continue
        # 4.Слово целиком
        if len(guess) > 1:
            if guess == word:
                mask = list(word)
                print("Вы угадали слово целиком!")
            else:
                errors += 1
                print("Неверное слово! Штраф: 1 ошибка.")
            continue
        # 5.Одиночная буква
        letter = guess
        if letter in guessed:
            print("Эта буква уже была.")
            continue
        guessed.append(letter)
        if letter in word:
            for i in range(len(word)):
                if word[i] == letter:
                    mask[i] = letter
            print("Есть такая буква!")
        else:
            errors += 1
            print("Такой буквы нет!")
    # Завершение партии
    delete_save()   # прогресс больше не нужен
    print()
    if "*" not in mask:
        print("ПОБЕДА! Слово:", word)
    else:
        print(pics[-1])
        print("ПРОИГРЫШ! Загаданное слово:", word)
    print("Категория: " + category)
    return "*" not in mask
#Главная функция
def main():
    print("=== ВИСЕЛИЦА ===")
    saved_state = None
    max_errors = None
    # Пробуем восстановить сохранённую партию
    saved = load_saved_game()
    if saved:
        ans = input("Найдена сохранённая партия. Продолжить? (да/нет): ").lower().strip()
        if ans == "да":
            saved_state = saved
            max_errors = saved["max_errors"]
        else:
            delete_save()
    while True:
        # Если уровня ещё нет (первый запуск или выбрали «сменить»)
        if max_errors is None:
            max_errors = choose_level()

        play_round(max_errors, saved_state)
        saved_state = None   # после восстановления больше не передаём
        # Меню после партии
        print("\nЧто дальше?")
        print("  1 — сыграть ещё (тот же уровень)")
        print("  2 — сменить уровень сложности")
        print("  3 — выйти")
        choice = input("Ваш выбор (1/2/3): ").strip()
        if choice == "1":continue
        elif choice == "2": max_errors = None
        elif choice == "3": break
        else: print("Некорректный ввод, попробуйте снова.")
    print("Спасибо за игру!")
if __name__ == "__main__":
    main()