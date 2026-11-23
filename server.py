from http.server import HTTPServer
from models.client_manager import ClientManager
from controllers.main_controller import MainController

def run():
    # 1. Инициализируем модель (Наш менеджер)
    manager = ClientManager("test_data.json") 
    
    # 2. Передаем менеджер в контроллер
    MainController.manager = manager
    
    # 3. Запускаем сервер
    server = HTTPServer(('localhost', 8000), MainController)
    print("Сервер запущен на http://localhost:8000")
    server.serve_forever()

if __name__ == "__main__":
    run()