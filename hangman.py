import random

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

# ---------- Выбор уровня ----------
print("=== ВИСЕЛИЦА ===")
print("Уровни сложности:")
print("  1 — Лёгкий  (10 попыток)")
print("  2 — Средний (7 попыток)")
print("  3 — Сложный (5 попыток)")
while True:
    choice = input("Выберите уровень (1/2/3): ").strip()
    if choice == "1":
        max_errors = 10
        break
    elif choice == "2":
        max_errors = 7
        break
    elif choice == "3":
        max_errors = 5
        break
    else:
        print("Введите 1, 2 или 3!")

# ---------- Игровой цикл ----------
play_again = "да"
while play_again == "да":
    category, word = random.choice(word_bank)
    guessed = []
    mask = ["*"] * len(word)
    errors = 0
    hint_used = False

    print("\nПодсказка: можно вводить одну букву или слово целиком.")
    print("Угадаете слово целиком — победа. Ошибётесь — 1 штрафная ошибка.")

    while "*" in mask and errors < max_errors:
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
                print(f"🔍 Подсказка: категория — «{category}»")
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

    print()
    if "*" not in mask:
        print("ПОБЕДА! Слово:", word)
    else:
        print(pics[-1])
        print("ПРОИГРЫШ! Загаданное слово:", word)
    print("Категория: " + category)

    play_again = input("\nСыграть ещё? (да/нет): ").lower().strip()

print("Спасибо за игру!")