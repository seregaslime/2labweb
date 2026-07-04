import socket
import time
import datetime

# Настройки сервера
host = '127.0.0.1'
port = 12345

def write_log(message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} - {message}\n"
    print(log_entry.strip())
    with open("sync_server.log", "a") as log_file:
        log_file.write(log_entry)
        log_file.flush()

# Создание сокета
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((host, port))
s.listen(0)

write_log(f"Сервер запущен: {host}:{port}")

try:
    while True:
        # Принятие подключения
        conn, addr = s.accept()
        client_ip = addr[0]
        
        write_log(f"Подключен клиент {client_ip}")
        
        try:
            while True:
                # Получение данных от клиента
                data = conn.recv(1024).decode()
                if not data:
                    break
                
                write_log(f"получено сообщение от клиента {client_ip}: {data}")
                
                # Имитация обработки (3 секунды)
                time.sleep(3)
                
                # Зеркальное отражение строки и добавление информации
                rev_msg = data[::-1]
                response = f"{rev_msg}. Сервер сделан Ильиным Сергеем Алексеевичем М3O-107БВ-24\n"
                
                # Отправка ответа
                conn.sendall(response.encode())
                
                write_log(f"отправка сообщения клиенту {client_ip}: {response.strip()}")
                
        except Exception as e:
            write_log(f"ошибка {client_ip}: {e}")
        finally:
            # Закрытие соединения
            conn.close()
            write_log(f"клиент {client_ip} отключился")
            
except KeyboardInterrupt:
    write_log("сервер закрыт")
finally:
    # Закрытие сокета
    s.close()