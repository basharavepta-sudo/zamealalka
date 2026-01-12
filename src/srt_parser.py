"""
SRT Parser - читает и парсит SRT файлы субтитров
"""
import re
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class Subtitle:
    """Класс для хранения одного субтитра"""
    index: int
    start_time: float  # в секундах
    end_time: float    # в секундах
    text: str

    @property
    def duration(self) -> float:
        """Длительность показа субтитра в секундах"""
        return self.end_time - self.start_time

    @property
    def character_count(self) -> int:
        """Количество символов в тексте"""
        return len(self.text)

    @property
    def cps(self) -> float:
        """Characters Per Second - символов в секунду"""
        if self.duration == 0:
            return 0
        return self.character_count / self.duration


def parse_time(time_str: str) -> float:
    """
    Конвертирует время из формата SRT (HH:MM:SS,mmm) в секунды

    Args:
        time_str: Время в формате "00:00:01,500"

    Returns:
        float: Время в секундах
    """
    # Заменяем запятую на точку для миллисекунд
    time_str = time_str.replace(',', '.')

    # Парсим HH:MM:SS.mmm
    match = re.match(r'(\d+):(\d+):(\d+)\.(\d+)', time_str)
    if not match:
        raise ValueError(f"Неверный формат времени: {time_str}")

    hours, minutes, seconds, milliseconds = match.groups()

    total_seconds = (
        int(hours) * 3600 +
        int(minutes) * 60 +
        int(seconds) +
        int(milliseconds) / 1000
    )

    return total_seconds


def format_time(seconds: float) -> str:
    """
    Конвертирует секунды в формат SRT (HH:MM:SS,mmm)

    Args:
        seconds: Время в секундах

    Returns:
        str: Время в формате "00:00:01,500"
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    milliseconds = int((seconds % 1) * 1000)

    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def parse_srt(file_path: str) -> List[Subtitle]:
    """
    Парсит SRT файл и возвращает список субтитров

    Args:
        file_path: Путь к SRT файлу

    Returns:
        List[Subtitle]: Список распарсенных субтитров
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Разделяем на блоки субтитров (пустая строка между блоками)
    blocks = re.split(r'\n\s*\n', content.strip())

    subtitles = []

    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 3:
            continue  # Пропускаем некорректные блоки

        try:
            # Первая строка - индекс
            index = int(lines[0].strip())

            # Вторая строка - временной диапазон
            time_match = re.match(r'(\S+)\s*-->\s*(\S+)', lines[1])
            if not time_match:
                continue

            start_time_str, end_time_str = time_match.groups()
            start_time = parse_time(start_time_str)
            end_time = parse_time(end_time_str)

            # Остальные строки - текст
            text = '\n'.join(lines[2:])

            subtitle = Subtitle(
                index=index,
                start_time=start_time,
                end_time=end_time,
                text=text
            )

            subtitles.append(subtitle)

        except (ValueError, IndexError) as e:
            print(f"Предупреждение: пропущен блок субтитра из-за ошибки: {e}")
            continue

    return subtitles


def save_srt(subtitles: List[Subtitle], file_path: str):
    """
    Сохраняет субтитры в SRT файл

    Args:
        subtitles: Список субтитров
        file_path: Путь для сохранения файла
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        for i, sub in enumerate(subtitles, 1):
            f.write(f"{i}\n")
            f.write(f"{format_time(sub.start_time)} --> {format_time(sub.end_time)}\n")
            f.write(f"{sub.text}\n\n")
