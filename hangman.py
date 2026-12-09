import random
import json
import os

SAVE_FILE = "save.json"

# ---------- Загрузка словаря с категориями ----------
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

# ---------- Картинки виселицы ----------
pics = [
    "  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========",
    "  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========",
]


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
    """Удаляет файл сохранения."""
    if os.path.exists(SAVE_FILE):
        try:
            os.remove(SAVE_FILE)
        except OSError:
            pass


def choose_level():
    """Запрашивает уровень, возвращает лимит ошибок."""
    print("Уровни сложности:")
    print("  1 — Лёгкий  (10 попыток)")
    print("  2 — Средний (7 попыток)")
    print("  3 — Сложный (5 попыток)")
    while True:
        choice = input("Выберите уровень (1/2/3): ").strip()
        if choice == "1":
            return 10
        elif choice == "2":
            return 7
        elif choice == "3":
            return 5
        else:
            print("Введите 1, 2 или 3!")


def play_round(max_errors, saved_state=None):
    """Проводит одну партию. Если saved_state передан — восстанавливает."""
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
        print("\nПодсказка: можно вводить одну букву или слово целиком.")
        print("Угадаете слово целиком — победа. Ошибётесь — 1 штрафная ошибка.")

    while "*" in mask and errors < max_errors:
        save_game({
            "category": category,
            "word": word,
            "mask": mask,
            "guessed": guessed,
            "errors": errors,
            "max_errors": max_errors,
            "hint_used": hint_used,
        })

        stage = int(errors / max_errors * (len(pics) - 1))
        print("\n" + pics[stage])
        print("\nСлово:  " + " ".join(mask))
        print("Ошибки: " + str(errors) + "/" + str(max_errors))
        if guessed:
            print("Буквы:  " + ", ".join(sorted(guessed)))
        if hint_used:
            print("Категория (подсказка): " + category)

        hint_available = (errors > max_errors / 2) and not hint_used
        if hint_available:
            prompt = '\nВведите букву, слово или "подсказка": '
        else:
            prompt = "\nВведите букву или слово: "
        guess = input(prompt).lower().strip()

        if not guess:
            print("Введите букву или слово!")
            continue

        if guess in ("подсказка", "?"):
            if hint_used:
                print("Подсказка уже была использована.")
            elif not hint_available:
                print(f"Подсказка станет доступна при ошибках > {max_errors / 2:.1f}.")
            else:
                hint_used = True
                print(f"Подсказка: категория — «{category}»")
            continue

        if not guess.isalpha():
            print("Можно вводить только буквы!")
            continue

        if len(guess) > 1:
            if guess == word:
                mask = list(word)
                print("Вы угадали слово целиком!")
            else:
                errors += 1
                print("Неверное слово! Штраф: 1 ошибка.")
            continue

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

    delete_save()

    print()
    if "*" not in mask:
        print("ПОБЕДА! Слово:", word)
    else:
        print(pics[-1])
        print("ПРОИГРЫШ! Загаданное слово:", word)
    print("Категория: " + category)

    return "*" not in mask


def main():
    """Точка входа в программу."""
    print("=== ВИСЕЛИЦА ===")

    saved_state = None
    max_errors = None

    saved = load_saved_game()
    if saved:
        ans = input("Найдена сохранённая партия. Продолжить? (да/нет): ").lower().strip()
        if ans == "да":
            saved_state = saved
            max_errors = saved["max_errors"]
        else:
            delete_save()

    if max_errors is None:
        max_errors = choose_level()

    while True:
        play_round(max_errors, saved_state)
        saved_state = None
        answer = input("\nСыграть ещё? (да/нет): ").lower().strip()
        if answer != "да":
            break
    print("Спасибо за игру!")


if __name__ == "__main__":
    main()