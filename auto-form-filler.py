import time
from pynput import keyboard
from pynput.keyboard import Key, Controller
import pyotp

# Инициализация контроллера клавиатуры
keyboard_controller = Controller()

# Функция для генерации OTP
def generate_otp(secret):
    try:
        totp = pyotp.TOTP(secret)
        return totp.now()
    except Exception as e:
        print(f"Ошибка генерации OTP: {e}")
        return None

# Функция для обработки блока данных
def process_block(lines):
    keyboard_controller.release(Key.alt_l)
    
    for i, line in enumerate(lines):
        if line.startswith('otp:'):
            secret = line.split('otp:')[1].strip()
            otp = generate_otp(secret)
            if otp:
                keyboard_controller.type(otp)
        else:
            keyboard_controller.type(line)
        time.sleep(0.2)
        
        # Если текущая строка не последняя в блоке, нажимается Tab
        if i < len(lines) - 1:
            keyboard_controller.press(Key.tab)
            keyboard_controller.release(Key.tab)

# Функция для чтения файла и парсинга данных
def parse_file(file_path):
    blocks = {}
    current_block = None
    current_lines = []

    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()  # Убираем пробелы в начале и конце
            if line == '---':  # Блок заканчивается на ---
                if current_block:
                    blocks[current_block] = current_lines
                    current_block = None
                    current_lines = []
            elif not line:  # Пустая строка означает конец всех блоков
                break
            elif current_block is None:
                current_block = line
            else:
                current_lines.append(line)
    return blocks

# Функция обработки нажатий клавиш
def on_press(key):
    global current_alt_pressed
    try:
        if key == keyboard.Key.alt_l:
            current_alt_pressed = True
        
        if current_alt_pressed:
            if isinstance(key, keyboard.KeyCode):
                combination = f'Alt + {key.char}'
                print(f"Проверяем комбинацию: {combination}")
                if combination in blocks:
                    print(f"Комбинация найдена: {combination}")
                    process_block(blocks[combination])
                    current_alt_pressed = False
                else:
                    print(f"Комбинация не найдена: {combination}")
    except Exception as e:
        print(f"Ошибка в on_press: {e}")

# Функция отпускания клавиши
def on_release(key):
    global current_alt_pressed
    if key == keyboard.Key.alt_l:
        current_alt_pressed = False

# Основная функция
def main():
    global blocks, current_alt_pressed
    blocks = parse_file('data.txt')
    print(f"Загруженные комбинации: {list(blocks.keys())}")
    current_alt_pressed = False
    
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        print("Скрипт запущен. Ожидание комбинаций клавиш...")
        listener.join()

if __name__ == "__main__":
    main()
