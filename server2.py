import asyncio
import datetime
from concurrent.futures import ThreadPoolExecutor  # Для многопоточности

# Настройки сервера
host = '127.0.0.1'
port = 12345
log_filename = "async_server_log.txt"

# Создаем пул потоков (4 потока)
thread_pool = ThreadPoolExecutor(max_workers=4)

def sync_write_log(log_entry: str):
    """Синхронная запись в лог-файл (выполняется в отдельном потоке)"""
    with open(log_filename, "a") as log_file:
        log_file.write(log_entry)

async def client_handler(reader, writer):
    addr = writer.get_extra_info('peername')
    client_ip = addr[0]
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} - Клиент подключен: {client_ip}\n"
    print(log_entry.strip())
    
    # Запускаем запись в лог в отдельном потоке
    await asyncio.get_event_loop().run_in_executor(
        thread_pool,
        sync_write_log, log_entry
    )
    
    try:
        while True:
            data = await reader.read(1024)
            if not data:
                break
            
            message = data.decode()
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"{timestamp} - Получено от {client_ip}: {message}\n"
            print(log_entry.strip())
            
            # Пишем в лог асинхронно через пул потоков
            await asyncio.get_event_loop().run_in_executor(
                thread_pool,
                sync_write_log, log_entry
            )
            
            # Имитируем обработку (3 секунды)
            await asyncio.sleep(3)
            
            # Зеркалим строку и добавляем информацию
            rev_msg = message[::-1]
            response = f"{rev_msg}. Сервер сделан Ильиным Сергеем Алексеевичем М3O-107БВ-24\n"
            
            # Отправляем ответ клиенту (асинхронно)
            writer.write(response.encode())
            await writer.drain()
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"{timestamp} - Отправлено {client_ip}: {response.strip()}\n"
            print(log_entry.strip())
            
            # Снова пишем в лог в отдельном потоке
            await asyncio.get_event_loop().run_in_executor(
                thread_pool,
                sync_write_log, log_entry
            )
                
    except Exception as e:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - Ошибка с {client_ip}: {e}\n"
        print(log_entry.strip())
        await asyncio.get_event_loop().run_in_executor(
            thread_pool,
            sync_write_log, log_entry
        )
    finally:
        writer.close()
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - Клиент {client_ip} отключился\n"
        print(log_entry.strip())
        await asyncio.get_event_loop().run_in_executor(
            thread_pool,
            sync_write_log, log_entry
        )

async def main():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} - Асинхронный сервер запущен на {host}:{port}\n"
    print(log_entry.strip())
    
    # Записываем в лог через пул потоков
    await asyncio.get_event_loop().run_in_executor(
        thread_pool,
        sync_write_log, log_entry
    )
    
    server = await asyncio.start_server(
        client_handler,
        host, port
    )
    
    async with server:
        try:
            await server.serve_forever()
        except asyncio.CancelledError:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"{timestamp} - Сервер остановлен\n"
            print(log_entry.strip())
            await asyncio.get_event_loop().run_in_executor(
                thread_pool,
                sync_write_log, log_entry
            )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - Сервер завершил работу (Ctrl+C)\n"
        print(log_entry.strip())
        # Последняя запись в лог (синхронно, так как событийный цикл уже завершается)
        with open(log_filename, "a") as log_file:
            log_file.write(log_entry)
    finally:
        # Останавливаем пул потоков
        thread_pool.shutdown()