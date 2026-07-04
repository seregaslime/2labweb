#include <iostream>
#include <fstream>
#include <string>
#include <ctime>
#include <cstring>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <thread>  // Для std::this_thread::sleep_for
#include <chrono>  // Для std::chrono::seconds

std::string currentTime() {
    time_t now = time(0);
    tm* ltm = localtime(&now);
    char timeStr[64];
    strftime(timeStr, sizeof(timeStr), "%Y-%m-%d %H:%M:%S", ltm);
    return std::string(timeStr);
}

void log(const std::string& message) {
    std::ofstream logfile("client_log.txt", std::ios::app);
    logfile << "[" << currentTime() << "] " << message << std::endl;
}

void runClient(const std::string& serverIP, int port) {
    log("Запуск клиента");
    log("Подключение к серверу " + serverIP + ":" + std::to_string(port));

    // === Создание сокета ===
    int clientSocket = socket(AF_INET, SOCK_STREAM, 0);
    if (clientSocket < 0) {
        log("Ошибка создания сокета.");
        return;
    }

    sockaddr_in serverAddr;
    serverAddr.sin_family = AF_INET;
    serverAddr.sin_port = htons(port);
    inet_pton(AF_INET, serverIP.c_str(), &serverAddr.sin_addr);

    // === Подключение к серверу ===
    if (connect(clientSocket, (sockaddr*)&serverAddr, sizeof(serverAddr)) < 0) {
        log("Не удалось подключиться к серверу.");
        close(clientSocket);
        return;
    }
    log("Успешное подключение к серверу.");

    // === Задержка перед отправкой ===
    std::this_thread::sleep_for(std::chrono::seconds(3));  // Добавлена правильная работа с <thread> и <chrono>

    std::string message = "Ильин Сергей Алексеевич, группа М30-107БВ-24";
    send(clientSocket, message.c_str(), message.size(), 0);
    log("Отправлено сообщение: " + message);

    // === Получение ответа от сервера ===
    char buffer[1024];
    int bytesReceived = recv(clientSocket, buffer, sizeof(buffer)-1, 0);
    if (bytesReceived > 0) {
        buffer[bytesReceived] = '\0';
        std::string receivedMessage(buffer);
        log("Получено сообщение: " + receivedMessage);
    } else {
        log("Ошибка при получении сообщения.");
    }

    // === Закрытие соединения ===
    close(clientSocket);
    log("Отключение от сервера.");
}

int main() {
    std::string serverIP;
    int port;

    // === Чтение конфигурации ===
    std::ifstream config("config.txt");
    if (!config.is_open()) {
        std::cerr << "Ошибка открытия config.txt" << std::endl;
        return 1;
    }
    getline(config, serverIP);
    config >> port;
    config.close();

    runClient(serverIP, port);

    return 0;
}
