"""
Video Processor - обработка видео с помощью FFmpeg
"""
import subprocess
import os
import shutil
from typing import Optional


class VideoProcessor:
    """Обработчик видео файлов"""

    @staticmethod
    def check_ffmpeg() -> bool:
        """
        Проверяет наличие FFmpeg в системе

        Returns:
            bool: True если FFmpeg установлен
        """
        return shutil.which('ffmpeg') is not None

    @staticmethod
    def get_video_duration(video_path: str) -> Optional[float]:
        """
        Получает длительность видео в секундах

        Args:
            video_path: Путь к видео файлу

        Returns:
            float: Длительность в секундах или None при ошибке
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                video_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            duration = float(result.stdout.strip())
            return duration

        except (subprocess.CalledProcessError, ValueError, FileNotFoundError):
            return None

    @staticmethod
    def slowdown_video(
        input_path: str,
        output_path: str,
        slowdown_factor: float,
        preserve_pitch: bool = True,
        quality: str = 'high'
    ) -> bool:
        """
        Замедляет видео с заданным коэффициентом

        Args:
            input_path: Путь к входному видео
            output_path: Путь к выходному видео
            slowdown_factor: Коэффициент замедления (2.0 = в 2 раза медленнее)
            preserve_pitch: Сохранять ли высоту звука
            quality: Качество вывода ('high', 'medium', 'low')

        Returns:
            bool: True если успешно
        """
        if not os.path.exists(input_path):
            print(f"Ошибка: файл не найден: {input_path}")
            return False

        if not VideoProcessor.check_ffmpeg():
            print("Ошибка: FFmpeg не установлен")
            return False

        # Вычисляем скорость видео и аудио
        # Для замедления нужно использовать значение меньше 1
        video_speed = 1.0 / slowdown_factor
        audio_speed = 1.0 / slowdown_factor

        # Настройки качества
        quality_settings = {
            'high': {'crf': '18', 'preset': 'slow'},
            'medium': {'crf': '23', 'preset': 'medium'},
            'low': {'crf': '28', 'preset': 'fast'}
        }

        settings = quality_settings.get(quality, quality_settings['high'])

        # Строим команду FFmpeg
        cmd = ['ffmpeg', '-i', input_path]

        # Фильтр для видео
        video_filter = f"setpts={slowdown_factor}*PTS"

        # Фильтр для аудио
        if preserve_pitch:
            # atempo может изменять скорость от 0.5 до 2.0
            # Для больших значений нужно применять несколько раз
            audio_filter = VideoProcessor._build_atempo_filter(audio_speed)
        else:
            audio_filter = f"atempo={audio_speed}"

        cmd.extend([
            '-filter:v', video_filter,
            '-filter:a', audio_filter,
            '-crf', settings['crf'],
            '-preset', settings['preset'],
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-y',  # Перезаписывать выходной файл
            output_path
        ])

        print("Запуск обработки видео...")
        print(f"Коэффициент замедления: {slowdown_factor:.2f}x")
        print(f"Качество: {quality}")
        print(f"Сохранение высоты звука: {'Да' if preserve_pitch else 'Нет'}")
        print()

        try:
            # Запускаем FFmpeg
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )

            # Показываем прогресс
            for line in process.stderr:
                # FFmpeg выводит прогресс в stderr
                if 'time=' in line:
                    print(f"\r{line.strip()}", end='', flush=True)

            process.wait()

            if process.returncode == 0:
                print("\n\nВидео успешно обработано!")
                return True
            else:
                print("\n\nОшибка при обработке видео")
                return False

        except Exception as e:
            print(f"\nОшибка: {e}")
            return False

    @staticmethod
    def _build_atempo_filter(speed: float) -> str:
        """
        Создает цепочку atempo фильтров для больших изменений скорости

        atempo поддерживает диапазон 0.5-2.0, для больших изменений
        нужно применять фильтр несколько раз

        Args:
            speed: Требуемая скорость

        Returns:
            str: Строка фильтра
        """
        if 0.5 <= speed <= 2.0:
            return f"atempo={speed}"

        # Разбиваем на несколько шагов
        filters = []
        current_speed = speed

        while current_speed < 0.5:
            filters.append("atempo=0.5")
            current_speed /= 0.5

        while current_speed > 2.0:
            filters.append("atempo=2.0")
            current_speed /= 2.0

        if abs(current_speed - 1.0) > 0.001:  # Добавляем финальный фильтр если нужно
            filters.append(f"atempo={current_speed}")

        return ",".join(filters)

    @staticmethod
    def get_video_info(video_path: str) -> dict:
        """
        Получает информацию о видео файле

        Args:
            video_path: Путь к видео

        Returns:
            dict: Информация о видео
        """
        info = {
            'exists': os.path.exists(video_path),
            'size_mb': 0,
            'duration': 0
        }

        if info['exists']:
            info['size_mb'] = os.path.getsize(video_path) / (1024 * 1024)
            duration = VideoProcessor.get_video_duration(video_path)
            if duration:
                info['duration'] = duration

        return info
