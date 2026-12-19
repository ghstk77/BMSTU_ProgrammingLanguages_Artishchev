import re


CHECKS = (
    ('Дата', re.compile(r'(?:0[1-9]|[12][0-9]|3[01])\.(?:0[1-9]|1[0-2])\.(?:[0-9]{2}|[0-9]{4})')),
    ('Время', re.compile(r'(?:[01][0-9]|2[0-3])[.:][0-5][0-9]')),
    ('Целое число', re.compile(r'[+-]?[0-9]+')),
    ('Вещественное число', re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)')),
)

SEARCHES = (
    ('Натуральные числа', re.compile(r'(?<![0-9])0*[1-9][0-9]*(?![0-9])')),
    ('Заглавные фрагменты', re.compile(r'[А-ЯЁA-Z]+')),
    ('Слова с русской буквой перед цифрой', re.compile(r'\b[A-Za-zА-ЯЁа-яё0-9]*[А-ЯЁа-яё][A-Za-zА-ЯЁа-яё0-9]*[0-9][A-Za-zА-ЯЁа-яё0-9]*\b')),
    ('Слова с заглавной буквы', re.compile(r'\b[А-ЯЁA-Z][А-ЯЁа-яёA-Za-z]*\b')),
    ('Слова с гласной буквы', re.compile(r'\b[АЕЁИОУЫЭЮЯаеиёоуыэюяAEIOUYaeiouy][А-ЯЁа-яёA-Za-z]*\b')),
)


def main():
    for label, pattern in CHECKS:
        value = input(f'{label}: ').strip()
        print('Соответствует' if pattern.fullmatch(value) else 'Не соответствует')

    text = input('Текст для поиска: ')
    for label, pattern in SEARCHES:
        matches = pattern.findall(text)
        print(f'{label}: {", ".join(matches) or "нет"}')


if __name__ == '__main__':
    main()
