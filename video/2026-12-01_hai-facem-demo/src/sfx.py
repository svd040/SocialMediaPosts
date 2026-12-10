"""Звуки ролика (уровни подняты на 10 дБ после замера: удары были на 10–37 дБ тише речи): (id SFX Kit, секунда удара, дБ). Удар — по движению на экране (рисованное идёт «через два»)."""
import json, sys
SFX = [
    ('writing-pencil-write', 0.05, -12),   # карандаш пишет крючок
    ('pop-small-in', 0.72, -8),           # «?» над стулом
    ('whoosh-fast-soft', 2.26, -4),       # стул вылетает из кадра
    ('writing-pencil-tick', 2.42, 0),    # галочка
    ('whoosh-medium-soft', 2.94, -8),     # видоискатель уходит, телефон отъезжает
    ('foley-paper-slide', 3.49, 4),      # фото влетает
    ('foley-paper-slide', 4.05, 4),      # видео влетает
    ('foley-paper-slide', 5.17, 4),      # материалы влетают
    ('pop-small-in', 6.35, -4), ('pop-small-in', 6.51, -4), ('pop-small-in', 6.67, -4),  # падают в телефон
    ('pop-medium-in', 6.9, -4),          # чашка на экране
    ('whoosh-fast-soft', 7.18, -10),       # плашка
    ('click-button-soft', 7.48, -2),      # play
    ('data-bar-grow', 8.0, -8),           # полоса ролика
    ('whoosh-fast-soft', 8.23, -8),       # ролик уходит
    ('whoosh-medium-soft', 8.15, -8),     # карандаш входит
    ('writing-pencil-draw', 8.47, -2),    # рисует ноль
    ('writing-pencil-draw', 9.27, -6),    # дырка пончика
    ('pop-medium-in', 10.05, -6),         # ноль стал пончиком
    ('shimmer-short-sparkle', 9.95, -6),  # посыпка
    ('whoosh-fast-soft', 10.16, -10),      # карандаш уходит
    ('move-bounce', 10.44, -8),           # пончик подпрыгнул
    ('data-countup-medium', 10.6, -8), ('data-number-land', 12.3, -4),  # счётчик
    ('notification-message-in-soft', 11.62, -4), ('notification-message-in-soft', 11.94, -4), ('notification-message-in-soft', 12.33, -4),  # комментарии
    ('whoosh-medium-soft', 12.15, -10),    # пончик крутится
    ('whoosh-fast-medium', 12.76, -4),    # пончик → машина
    ('whoosh-fast-medium', 13.45, -6),    # машина рванула
    ('whoosh-medium-soft', 14.32, -6),    # всё уходит
    ('pop-medium-in', 14.54, -4),         # лампочка
    ('shimmer-medium-sparkle', 14.86, -2),# загорелась
    ('whoosh-fast-soft', 15.45, -8),      # лампочка падает
    ('pop-large-in', 15.76, -4),          # логотип
    ('whoosh-fast-medium', 16.03, -6),    # прыжок
    ('impact-light-firm', 16.29, 1),      # приземление — ключевой удар
    ('whoosh-medium-soft', 16.82, -8),    # телефон вверх
    ('writing-pencil-draw', 16.75, -6),   # поле комментария
    ('click-tap-soft', 17.35, -2), ('click-tap-soft', 17.45, -2),  # «+»
    ('pop-small-in', 17.72, -4),          # отправить
    ('writing-pencil-draw', 18.07, -2),   # стрелка вниз
    ('writing-pencil-tick', 18.49, -2),   # наконечник
]
if __name__ == '__main__':
    json.dump([[n, t] for n, t, _ in SFX], open(sys.argv[1] if len(sys.argv) > 1 else 'sfx.json', 'w'))
    print(len(SFX), 'звуков')
