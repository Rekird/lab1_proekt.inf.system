from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from models.client_manager import ClientManager
from controllers.main_controller import MainController
from controllers.add_controller import AddController

class Router(BaseHTTPRequestHandler):
    manager = None
    
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            MainController.manager = self.manager
            MainController.do_GET(self)  # Передаем self (Router) как handler
        elif path == "/add":
            AddController.manager = self.manager
            AddController.do_GET(self)
        else:
            self.send_error(404, "Page Not Found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/add":
            AddController.manager = self.manager
            AddController.do_POST(self)
        else:
            self.send_error(404, "Page Not Found")

def run():
    manager = ClientManager("test_data.json") 
    Router.manager = manager
    server = HTTPServer(('localhost', 8000), Router)
    print("Сервер запущен на http://localhost:8000")
    server.serve_forever()

if __name__ == "__main__":
    run()