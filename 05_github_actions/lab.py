import platform


def add(a, b):
    return a + b


def main():
    print("Привіт із GitHub Actions!")
    print(f"Версія Python: {platform.python_version()}")
    assert add(2, 3) == 5, "add() працює неправильно"
    print("Перевірка add(2, 3) == 5 пройшла успішно")


if __name__ == "__main__":
    main()
