import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from models.client_manager import ClientManager
from models.observer import ClientRepositoryObserver
from models.item_rep_json import PledgedItem_rep_json
from models.contract_rep_json import Contract_rep_json
from controllers.main_controller import MainController
from controllers.add_controller import AddController
from controllers.edit_controller import EditController
from controllers.delete_controller import DeleteController
from controllers.item_controller import ItemController
from controllers.contract_controller import ContractController


class Router(BaseHTTPRequestHandler):
    manager = None
    observer = None
    item_repo = None
    contract_repo = None

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            MainController.manager = self.manager
            MainController.do_GET(self)
        elif path == "/add":
            AddController.manager = self.manager
            AddController.observer = self.observer
            AddController.do_GET(self)
        elif path == "/edit":
            EditController.manager = self.manager
            EditController.observer = self.observer
            EditController.do_GET(self)
        elif path == "/delete":
            DeleteController.manager = self.manager
            DeleteController.observer = self.observer
            DeleteController.do_GET(self)
        elif path == "/details":
            MainController.manager = self.manager
            MainController.do_GET(self)
        elif path.startswith("/items"):
            ItemController.repo = self.item_repo
            ItemController.do_GET(self)
        elif path.startswith("/contracts"):
            ContractController.repo = self.contract_repo
            ContractController.client_manager = self.manager
            ContractController.item_repo = self.item_repo
            ContractController.do_GET(self)
        else:
            self.send_error(404, "Page Not Found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/add":
            AddController.manager = self.manager
            AddController.observer = self.observer
            AddController.do_POST(self)
        elif path == "/edit":
            EditController.manager = self.manager
            EditController.observer = self.observer
            EditController.do_POST(self)
        elif path.startswith("/items"):
            ItemController.repo = self.item_repo
            ItemController.do_POST(self)
        elif path.startswith("/contracts"):
            ContractController.repo = self.contract_repo
            ContractController.client_manager = self.manager
            ContractController.item_repo = self.item_repo
            ContractController.do_POST(self)
        else:
            self.send_error(404, "Page Not Found")


def run():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    manager = ClientManager(os.path.join(base_dir, "test_data.json"))
    observer = ClientRepositoryObserver(manager)
    observer.attach(MainController)
    observer.trigger_update()

    Router.manager = manager
    Router.observer = observer
    Router.item_repo = PledgedItem_rep_json(os.path.join(base_dir, "items_data.json"))
    Router.contract_repo = Contract_rep_json(os.path.join(base_dir, "contracts_data.json"))

    server = HTTPServer(('localhost', 8000), Router)
    print("Сервер запущен на http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
        server.server_close()


if __name__ == "__main__":
    run()
