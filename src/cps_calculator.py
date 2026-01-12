"""
CPS Calculator - вычисляет CPS и необходимое замедление
"""
from typing import List, Tuple
from src.srt_parser import Subtitle


class CPSAnalyzer:
    """Анализатор CPS для субтитров"""

    def __init__(self, subtitles: List[Subtitle], target_cps: float = 17.0):
        """
        Args:
            subtitles: Список субтитров для анализа
            target_cps: Целевой CPS (по умолчанию 17)
        """
        self.subtitles = subtitles
        self.target_cps = target_cps

    def find_max_cps(self) -> Tuple[float, Subtitle]:
        """
        Находит максимальный CPS среди всех субтитров

        Returns:
            Tuple[float, Subtitle]: (максимальный CPS, субтитр с этим CPS)
        """
        if not self.subtitles:
            return 0.0, None

        max_cps = 0.0
        max_subtitle = None

        for subtitle in self.subtitles:
            if subtitle.cps > max_cps:
                max_cps = subtitle.cps
                max_subtitle = subtitle

        return max_cps, max_subtitle

    def calculate_slowdown_factor(self) -> float:
        """
        Вычисляет коэффициент замедления для достижения целевого CPS

        Returns:
            float: Коэффициент замедления (например, 2.0 означает замедление в 2 раза)
        """
        max_cps, _ = self.find_max_cps()

        if max_cps == 0 or max_cps <= self.target_cps:
            return 1.0  # Замедление не требуется

        slowdown_factor = max_cps / self.target_cps
        return slowdown_factor

    def calculate_time_extension(self) -> float:
        """
        Вычисляет необходимое добавочное время в секундах

        Returns:
            float: Дополнительное время в секундах, которое нужно добавить
        """
        if not self.subtitles:
            return 0.0

        # Получаем общую длительность всех субтитров
        total_duration = self.subtitles[-1].end_time

        slowdown_factor = self.calculate_slowdown_factor()

        # Новая длительность
        new_duration = total_duration * slowdown_factor

        # Разница - это добавочное время
        time_extension = new_duration - total_duration

        return time_extension

    def get_statistics(self) -> dict:
        """
        Возвращает статистику по субтитрам

        Returns:
            dict: Словарь со статистикой
        """
        if not self.subtitles:
            return {
                'total_subtitles': 0,
                'total_duration': 0,
                'max_cps': 0,
                'min_cps': 0,
                'avg_cps': 0,
                'slowdown_factor': 1.0,
                'time_extension': 0,
                'new_duration': 0
            }

        max_cps, max_sub = self.find_max_cps()

        # Минимальный CPS (исключая нулевые)
        non_zero_cps = [s.cps for s in self.subtitles if s.cps > 0]
        min_cps = min(non_zero_cps) if non_zero_cps else 0

        # Средний CPS
        avg_cps = sum(s.cps for s in self.subtitles) / len(self.subtitles)

        total_duration = self.subtitles[-1].end_time
        slowdown_factor = self.calculate_slowdown_factor()
        time_extension = self.calculate_time_extension()
        new_duration = total_duration + time_extension

        return {
            'total_subtitles': len(self.subtitles),
            'total_duration': total_duration,
            'max_cps': max_cps,
            'max_cps_subtitle': max_sub,
            'min_cps': min_cps,
            'avg_cps': avg_cps,
            'target_cps': self.target_cps,
            'slowdown_factor': slowdown_factor,
            'time_extension': time_extension,
            'new_duration': new_duration
        }

    def print_statistics(self):
        """Выводит статистику в консоль"""
        stats = self.get_statistics()

        print("=" * 60)
        print("АНАЛИЗ СУБТИТРОВ")
        print("=" * 60)
        print(f"Всего субтитров: {stats['total_subtitles']}")
        print(f"Общая длительность: {stats['total_duration']:.2f} сек ({stats['total_duration']/60:.2f} мин)")
        print()
        print(f"CPS статистика:")
        print(f"  Максимальный CPS: {stats['max_cps']:.2f}")
        print(f"  Минимальный CPS: {stats['min_cps']:.2f}")
        print(f"  Средний CPS: {stats['avg_cps']:.2f}")
        print(f"  Целевой CPS: {stats['target_cps']:.2f}")
        print()

        if stats['max_cps_subtitle']:
            max_sub = stats['max_cps_subtitle']
            print(f"Субтитр с максимальным CPS (#{max_sub.index}):")
            print(f"  Текст: {max_sub.text[:50]}...")
            print(f"  CPS: {max_sub.cps:.2f}")
            print(f"  Длительность: {max_sub.duration:.2f} сек")
            print()

        print(f"Необходимое замедление:")
        print(f"  Коэффициент: {stats['slowdown_factor']:.2f}x")
        print(f"  Добавочное время: {stats['time_extension']:.2f} сек ({stats['time_extension']/60:.2f} мин)")
        print(f"  Новая длительность: {stats['new_duration']:.2f} сек ({stats['new_duration']/60:.2f} мин)")
        print("=" * 60)
