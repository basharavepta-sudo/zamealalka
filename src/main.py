#!/usr/bin/env python3
"""
Zamealalka - Замедление видео по субтитрам для оптимальной читаемости

Автоматически анализирует SRT файлы, находит максимальный CPS (символов в секунду),
и замедляет видео так, чтобы максимальный CPS стал равен целевому значению (по умолчанию 17).
"""
import argparse
import os
import sys
from pathlib import Path

from src.srt_parser import parse_srt, save_srt
from src.cps_calculator import CPSAnalyzer
from src.subtitle_adjuster import SubtitleAdjuster
from src.video_processor import VideoProcessor


def main():
    parser = argparse.ArgumentParser(
        description='Замедление видео по субтитрам для оптимальной читаемости',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s video.mp4 subtitles.srt
  %(prog)s video.mp4 subtitles.srt --target-cps 15
  %(prog)s video.mp4 subtitles.srt --output-video slow_video.mp4
  %(prog)s video.mp4 subtitles.srt --analyze-only
        """
    )

    parser.add_argument('video', help='Путь к видео файлу')
    parser.add_argument('subtitles', help='Путь к SRT файлу субтитров')
    parser.add_argument(
        '--target-cps',
        type=float,
        default=17.0,
        help='Целевой CPS (символов в секунду), по умолчанию 17'
    )
    parser.add_argument(
        '--output-video',
        help='Путь к выходному видео файлу (по умолчанию: {input}_slow.{ext})'
    )
    parser.add_argument(
        '--output-srt',
        help='Путь к выходному SRT файлу (по умолчанию: {input}_adjusted.srt)'
    )
    parser.add_argument(
        '--quality',
        choices=['high', 'medium', 'low'],
        default='high',
        help='Качество выходного видео (по умолчанию: high)'
    )
    parser.add_argument(
        '--no-preserve-pitch',
        action='store_true',
        help='Не сохранять высоту звука при замедлении'
    )
    parser.add_argument(
        '--analyze-only',
        action='store_true',
        help='Только проанализировать субтитры, не обрабатывать видео'
    )

    args = parser.parse_args()

    # Проверка входных файлов
    if not os.path.exists(args.video):
        print(f"Ошибка: видео файл не найден: {args.video}")
        return 1

    if not os.path.exists(args.subtitles):
        print(f"Ошибка: SRT файл не найден: {args.subtitles}")
        return 1

    # Определяем выходные файлы
    if not args.output_video:
        video_path = Path(args.video)
        args.output_video = str(video_path.parent / f"{video_path.stem}_slow{video_path.suffix}")

    if not args.output_srt:
        srt_path = Path(args.subtitles)
        args.output_srt = str(srt_path.parent / f"{srt_path.stem}_adjusted{srt_path.suffix}")

    print("=" * 60)
    print("ZAMEALALKA - Замедление видео по субтитрам")
    print("=" * 60)
    print()

    # Шаг 1: Парсим SRT файл
    print("📖 Шаг 1: Чтение субтитров...")
    try:
        subtitles = parse_srt(args.subtitles)
        print(f"✓ Прочитано субтитров: {len(subtitles)}")
    except Exception as e:
        print(f"✗ Ошибка при чтении SRT файла: {e}")
        return 1

    if not subtitles:
        print("Ошибка: SRT файл пуст или не содержит валидных субтитров")
        return 1

    print()

    # Шаг 2: Анализируем CPS
    print("🔍 Шаг 2: Анализ CPS (символов в секунду)...")
    analyzer = CPSAnalyzer(subtitles, target_cps=args.target_cps)
    analyzer.print_statistics()
    print()

    max_cps, _ = analyzer.find_max_cps()
    slowdown_factor = analyzer.calculate_slowdown_factor()

    # Если CPS уже меньше целевого
    if slowdown_factor <= 1.0:
        print("✓ Максимальный CPS уже меньше или равен целевому!")
        print("  Замедление не требуется.")
        return 0

    if args.analyze_only:
        print("Режим только анализа - обработка не выполняется.")
        return 0

    # Шаг 3: Корректируем субтитры
    print("⏱️  Шаг 3: Корректировка времени субтитров...")
    adjusted_subtitles = SubtitleAdjuster.adjust_timing(subtitles, slowdown_factor)

    # Проверяем корректность
    warnings = SubtitleAdjuster.validate_subtitles(adjusted_subtitles)
    if warnings:
        print("⚠️  Предупреждения при валидации:")
        for warning in warnings[:5]:  # Показываем первые 5
            print(f"  - {warning}")
        if len(warnings) > 5:
            print(f"  ... и еще {len(warnings) - 5} предупреждений")
        print()

    # Сохраняем откорректированные субтитры
    try:
        save_srt(adjusted_subtitles, args.output_srt)
        print(f"✓ Субтитры сохранены: {args.output_srt}")
    except Exception as e:
        print(f"✗ Ошибка при сохранении субтитров: {e}")
        return 1

    print()

    # Шаг 4: Обрабатываем видео
    print("🎬 Шаг 4: Обработка видео...")
    print()

    # Проверяем FFmpeg
    if not VideoProcessor.check_ffmpeg():
        print("✗ Ошибка: FFmpeg не установлен!")
        print("  Установите FFmpeg для обработки видео:")
        print("  - Ubuntu/Debian: sudo apt-get install ffmpeg")
        print("  - MacOS: brew install ffmpeg")
        print("  - Windows: скачайте с https://ffmpeg.org/download.html")
        return 1

    # Получаем информацию о видео
    video_info = VideoProcessor.get_video_info(args.video)
    print(f"Входное видео:")
    print(f"  Размер: {video_info['size_mb']:.2f} MB")
    print(f"  Длительность: {video_info['duration']:.2f} сек ({video_info['duration']/60:.2f} мин)")
    print()

    # Обрабатываем видео
    success = VideoProcessor.slowdown_video(
        input_path=args.video,
        output_path=args.output_video,
        slowdown_factor=slowdown_factor,
        preserve_pitch=not args.no_preserve_pitch,
        quality=args.quality
    )

    if success:
        output_info = VideoProcessor.get_video_info(args.output_video)
        print()
        print("=" * 60)
        print("✓ ОБРАБОТКА ЗАВЕРШЕНА УСПЕШНО!")
        print("=" * 60)
        print(f"Выходное видео: {args.output_video}")
        print(f"  Размер: {output_info['size_mb']:.2f} MB")
        print(f"  Длительность: {output_info['duration']:.2f} сек ({output_info['duration']/60:.2f} мин)")
        print()
        print(f"Выходные субтитры: {args.output_srt}")
        print("=" * 60)
        return 0
    else:
        print("✗ Ошибка при обработке видео")
        return 1


if __name__ == '__main__':
    sys.exit(main())
