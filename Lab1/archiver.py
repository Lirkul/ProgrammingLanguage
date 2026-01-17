import argparse
import os
import tarfile
import time
from pathlib import Path
from typing import Union, Optional
from compression import zstd
import bz2 

def create_tar_archive(source_path: Path, tar_output_file: Path) -> None:
    
    try:
        
        with tarfile.open(tar_output_file, "w") as tar:
            
            tar.add(source_path, arcname=source_path.name)
        
    except Exception as e:
        print(f"Ошибка при создании tar-архива: {e}")
        raise

def extract_tar_archive(tar_file: Path, extract_path: Path) -> None:
    
    try:
        with tarfile.open(tar_file, "r") as tar:
            
            tar.extractall(path=extract_path)
        
    except Exception as e:
        print(f"Ошибка при распаковке tar-архива: {e}")
        raise



def compress_zstd(source_file: Path, output_file: Path) -> None:
    
    try:
        with (
        open(source_file, 'rb') as f_in,
        zstd.open(output_file, 'wb') as f_out
        ):
            data = f_in.read()
            
            f_out.write(data)

        
    except zstd.ZstdError as e:
        print(f"Ошибка Zstandard при архивации: {e}")
        raise
    except Exception as e:
        print(f"Непредвиденная ошибка при архивации Zstandard: {e}")
        raise

def decompress_zstd(source_file: Path, output_file: Path) -> None:
    
    try:
        with(
            zstd.open(source_file, 'rb') as f_in,
            open(output_file, 'wb') as f_out

        ):
            data = f_in.read()
            
            f_out.write(data)
    except zstd.ZstdError as e:
        print(f"Ошибка Zstandard при распаковке: {e}")
        raise
    except Exception as e:
        print(f"Непредвиденная ошибка при распаковке Zstandard: {e}")
        raise



def compress_bz2(source_file: Path, output_file: Path) -> None:
 
    try:
        with(
            open(source_file, 'rb') as f_in,
            bz2.open(output_file, 'wb') as f_out
        ):
            data = f_in.read()
            
            f_out.write(data)
            
    except Exception as e:
        print(f"Ошибка при архивации Bzip2: {e}")
        raise
def decompress_bz2(source_file: Path, output_file: Path) -> None:

    try:
        with (
            bz2.open(source_file, 'rb') as f_in,

            open(output_file, 'wb') as f_out
        ):
            data = f_in.read()
            
            f_out.write(data)
    except Exception as e:
        print(f"Ошибка при распаковке Bzip2: {e}")
        raise

    
def main():
    
    parser = argparse.ArgumentParser(description="Инструмент для интерактивного или командного архивирования/распаковки файлов с использованием Zstd и Bzip2.")
    
    parser.add_argument('--mode', type=str, choices=['compress', 'decompress'], help="Режим работы: 'compress' (архивация) или 'decompress' (распаковка).", required=False)
    
    parser.add_argument('--source', type=str, help="Исходный путь (файл или директория) для обработки.", required=False)
    
    parser.add_argument('--target', type=str, help="Целевая ДИРЕКТОРИЯ, куда будет сохранен результат.", required=False)
    
    parser.add_argument('--algorithm', type=str, choices=['zst', 'bz2'], help="Алгоритм сжатия: 'zst' или 'bz2'. Обязателен при процедуре сжатия.", required=False)
    
    parser.add_argument('--benchmark', action='store_true', help="Включает замер времени выполнения операции.", required=False)
    
    args = parser.parse_args()
    
    is_cli_mode = args.mode is not None or args.source is not None or args.target is not None

    if is_cli_mode:
         
        
        
        if args.mode is None or args.source is None or args.target is None:
            parser.error("В режиме командной строки требуется указать --mode, --source и --target.")
            return

        mode = args.mode
        source = args.source
        target = args.target
        algorithm = args.algorithm
        benchmark = args.benchmark
        
        
        if mode == 'compress' and algorithm is None:
             parser.error("Для режима 'compress' обязательно требуется указать --algorithm (zst или bz2).")
             return
        
        source_path = Path(source)
        target_dir = Path(target)
        
        
        if not source_path.exists():
            print(f"Ошибка: Исходный путь не существует: {source}")
            return

        
        try:
            if not target_dir.exists():
                target_dir.mkdir(parents=True, exist_ok=True)
                print(f"-> Создана целевая директория: {target_dir}")
        except OSError as e:
            print(f"Ошибка: Не удалось создать целевую директорию {target_dir}: {e}")
            return
            
        
        start_time: Optional[float] = time.time() if benchmark else None

        
        try:
            if mode == 'compress':
                
                temp_source = source_path
                cleanup_temp_tar = False
                target_ext = f".{algorithm}"
                
                if source_path.is_dir():
                    
                    final_target_name = source_path.name + ".tar" + target_ext
                    
                    
                    
                    temp_tar_name = target_dir / (source_path.name + '.tar.tmp')
                    create_tar_archive(source_path, temp_tar_name)
                    
                    
                    temp_source = temp_tar_name
                    cleanup_temp_tar = True
                else:
                    
                    final_target_name = source_path.name + target_ext
                
                final_target_path = target_dir / final_target_name

                
                if algorithm == 'zst':
                    compress_zstd(temp_source, final_target_path)
                elif algorithm == 'bz2':
                    compress_bz2(temp_source, final_target_path)

                
                if cleanup_temp_tar and temp_source.exists():
                    os.remove(temp_source)

            elif mode == 'decompress':

                archive_suffix = source_path.suffix
                
                if archive_suffix not in ['.zst', '.bz2']:
                    print(f"Ошибка: Исходный файл {source_path.name} не имеет поддерживаемого архивного расширения.")
                    return
                
                
                if len(source_path.suffixes) >= 2 and source_path.suffixes[-2] == '.tar':
                    
                    
                    base_name = source_path.with_suffix('').with_suffix('').name
                    
                    
                    
                    extract_dir = target_dir / base_name 
                    
                    
                    
                    temp_tar = target_dir / (source_path.name.replace(archive_suffix, '') + '.tmp')
        
                    if archive_suffix == '.zst':
                        decompress_zstd(source_path, temp_tar)
                    elif archive_suffix == '.bz2':
                        decompress_bz2(source_path, temp_tar)

                    extract_tar_archive(temp_tar, extract_dir)
                    
                    if temp_tar.exists():
                        os.remove(temp_tar)
                
                elif archive_suffix in ['.zst', '.bz2']:
                    
                    final_target_name = source_path.with_suffix('').name
                    final_target_path = target_dir / final_target_name
                    
                    if archive_suffix == '.zst':
                        decompress_zstd(source_path, final_target_path)
                    elif archive_suffix == '.bz2':
                        decompress_bz2(source_path, final_target_path)
        
        except Exception as e:
            print(f"\nКритическая ошибка выполнения: {e}")
            
    
        if benchmark and start_time is not None:
            end_time = time.time()
            elapsed = end_time - start_time
            print(f"Общее время выполнения: {elapsed:.4f} секунд.")
        
        print("\nОперация в режиме командной строки завершена.")
        return 

    else:
        while True:
            print("\n" + "="*60)
            print("="*60)
            
            
            while True:
                mode_input = input("Выберите режим (compress - архивация, decompress - распаковка): ").strip().lower()
                if mode_input in ['compress', 'decompress']:
                    mode = mode_input
                    break
                print("Неверный режим. Введите 'compress' или 'decompress'.")

            source = input("Введите исходный путь (файл/директория): ").strip()
            target = input("Введите целевую ДИРЕКТОРИЮ для размещения результата: ").strip()
            
            source_path = Path(source)
            target_dir = Path(target)

            if not source_path.exists():
                print(f"Ошибка: Исходный путь не существует: {source}")
                continue 

            
            try:
                if not target_dir.exists():
                    target_dir.mkdir(parents=True, exist_ok=True)
                    print(f"-> Создана целевая директория: {target_dir}")
            except OSError as e:
                print(f"Ошибка: Не удалось создать целевую директорию {target_dir}: {e}")
                continue

            
            algorithm = None
            if mode == 'compress':
                while True:
                    alg_input = input("Выберите алгоритм (zst или bz2): ").strip().lower()
                    if alg_input in ['zst', 'bz2']:
                        algorithm = alg_input
                        break
                    print("Неверный алгоритм. Введите 'zst' или 'bz2'.")

            
            benchmark_input = input("Включить режим бенчмарка? (да/нет): ").strip().lower()
            benchmark = (benchmark_input == 'да' or benchmark_input == 'yes')

            
            start_time: Optional[float] = time.time() if benchmark else None

            
            try:
                if mode == 'compress':
                    
                    temp_source = source_path
                    cleanup_temp_tar = False
                    target_ext = f".{algorithm}"
                    
                    if source_path.is_dir():
                        
                        final_target_name = source_path.name + ".tar" + target_ext
                        
                        
                        
                        temp_tar_name = target_dir / (source_path.name + '.tar.tmp')
                        create_tar_archive(source_path, temp_tar_name)
                        
                        
                        temp_source = temp_tar_name
                        cleanup_temp_tar = True
                    else:
                        
                        final_target_name = source_path.name + target_ext
                    
                    final_target_path = target_dir / final_target_name

                    
                    if algorithm == 'zst':
                        compress_zstd(temp_source, final_target_path)
                    elif algorithm == 'bz2':
                        compress_bz2(temp_source, final_target_path)

                    
                    if cleanup_temp_tar and temp_source.exists():
                        os.remove(temp_source)

                elif mode == 'decompress':

                    archive_suffix = source_path.suffix
                    
                    if archive_suffix not in ['.zst', '.bz2']:
                        print(f"Ошибка: Исходный файл {source_path.name} не имеет поддерживаемого архивного расширения.")
                        continue 
                    
                    
                    if len(source_path.suffixes) >= 2 and source_path.suffixes[-2] == '.tar':
                        
                        
                        base_name = source_path.with_suffix('').with_suffix('').name
                        
                        
                        
                        extract_dir = target_dir / base_name 
                        
                        
                        
                        temp_tar = target_dir / (source_path.name.replace(archive_suffix, '') + '.tmp')
            
                        if archive_suffix == '.zst':
                            decompress_zstd(source_path, temp_tar)
                        elif archive_suffix == '.bz2':
                            decompress_bz2(source_path, temp_tar)

                        extract_tar_archive(temp_tar, extract_dir)
                        
                        if temp_tar.exists():
                            os.remove(temp_tar)
                    
                    elif archive_suffix in ['.zst', '.bz2']:
                        
                        final_target_name = source_path.with_suffix('').name
                        final_target_path = target_dir / final_target_name
                        
                        if archive_suffix == '.zst':
                            decompress_zstd(source_path, final_target_path)
                        elif archive_suffix == '.bz2':
                            decompress_bz2(source_path, final_target_path)
                    
            except Exception as e:
                print(f"\nКритическая ошибка выполнения: {e}")
                
            if benchmark and start_time is not None:
                end_time = time.time()
                elapsed = end_time - start_time
                print(f"Общее время выполнения: {elapsed:.4f} секунд.")
            
            while True:
                continue_input = input("\nХотите выполнить еще одну операцию? (да/нет): ").strip().lower()
                if continue_input in ['нет', 'no']:
                    print("\nРабота завершена.")
                    return 
                elif continue_input in ['да', 'yes']:
                    break 
                else:
                    print("Неверный ввод. Введите 'да' или 'нет'.")

if __name__ == "__main__":
    main()
