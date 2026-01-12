"""
Subtitle Adjuster - корректирует время субтитров
"""
from typing import List
from copy import deepcopy
from src.srt_parser import Subtitle


class SubtitleAdjuster:
    """Корректирует тайминги субтитров"""

    @staticmethod
    def adjust_timing(subtitles: List[Subtitle], slowdown_factor: float) -> List[Subtitle]:
        """
        Применяет коэффициент замедления ко всем субтитрам

        Args:
            subtitles: Список оригинальных субтитров
            slowdown_factor: Коэффициент замедления (например, 2.0 для замедления в 2 раза)

        Returns:
            List[Subtitle]: Новый список субтитров с откорректированным временем
        """
        adjusted_subtitles = []

        for subtitle in subtitles:
            # Создаем новый субтитр с откорректированным временем
            adjusted_sub = Subtitle(
                index=subtitle.index,
                start_time=subtitle.start_time * slowdown_factor,
                end_time=subtitle.end_time * slowdown_factor,
                text=subtitle.text
            )
            adjusted_subtitles.append(adjusted_sub)

        return adjusted_subtitles

    @staticmethod
    def validate_subtitles(subtitles: List[Subtitle]) -> List[str]:
        """
        Проверяет корректность субтитров

        Args:
            subtitles: Список субтитров для проверки

        Returns:
            List[str]: Список предупреждений (пустой, если все ок)
        """
        warnings = []

        for i, subtitle in enumerate(subtitles):
            # Проверка: end_time должен быть больше start_time
            if subtitle.end_time <= subtitle.start_time:
                warnings.append(
                    f"Субтитр #{subtitle.index}: конечное время меньше или равно начальному"
                )

            # Проверка: пересечение с следующим субтитром
            if i < len(subtitles) - 1:
                next_subtitle = subtitles[i + 1]
                if subtitle.end_time > next_subtitle.start_time:
                    warnings.append(
                        f"Субтитры #{subtitle.index} и #{next_subtitle.index} пересекаются"
                    )

            # Проверка: пустой текст
            if not subtitle.text.strip():
                warnings.append(f"Субтитр #{subtitle.index}: пустой текст")

        return warnings

    @staticmethod
    def add_time_offset(subtitles: List[Subtitle], offset: float) -> List[Subtitle]:
        """
        Добавляет смещение ко всем субтитрам

        Args:
            subtitles: Список субтитров
            offset: Смещение в секундах (может быть отрицательным)

        Returns:
            List[Subtitle]: Субтитры со смещенным временем
        """
        adjusted_subtitles = []

        for subtitle in subtitles:
            adjusted_sub = Subtitle(
                index=subtitle.index,
                start_time=max(0, subtitle.start_time + offset),  # Не даем уйти в минус
                end_time=max(0, subtitle.end_time + offset),
                text=subtitle.text
            )
            adjusted_subtitles.append(adjusted_sub)

        return adjusted_subtitles

    @staticmethod
    def get_duration_info(subtitles: List[Subtitle]) -> dict:
        """
        Получает информацию о длительности субтитров

        Args:
            subtitles: Список субтитров

        Returns:
            dict: Информация о длительности
        """
        if not subtitles:
            return {
                'start_time': 0,
                'end_time': 0,
                'total_duration': 0
            }

        return {
            'start_time': subtitles[0].start_time,
            'end_time': subtitles[-1].end_time,
            'total_duration': subtitles[-1].end_time - subtitles[0].start_time
        }
