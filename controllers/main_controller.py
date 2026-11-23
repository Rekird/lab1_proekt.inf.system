from http.server import BaseHTTPRequestHandler
import urllib.parse

class MainController(BaseHTTPRequestHandler):
    # Сюда мы передадим менеджер и наблюдателя из server.py
    manager = None 
    observer = None

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        
        if parsed_path.path == "/":
            self.show_main_page()
        elif parsed_path.path == "/details":
            self.show_details(parsed_path.query)
        else:
            self.send_error(404, "Not Found")

    def show_main_page(self):
        clients = self.manager.get_k_n_short_list(100, 1)
        
        html = """
        <html>
            <head>
                <meta charset="utf-8">
                <title>Клиенты</title>
                <style>
                    table { border-collapse: collapse; width: 50%; margin-top: 10px; }
                    th, td { border: 1px solid black; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                    .btn { display: inline-block; padding: 10px; background: green; color: white; text-decoration: none; }
                </style>
            </head>
            <body>
                <h1>Список клиентов</h1>
                <!-- target="_blank" открывает форму в новой вкладке -->
                <a href="/add" target="_blank" class="btn">+ Добавить клиента</a>
                <table>
                    <tr>
                        <th>Клиент</th>
                        <th>Телефон</th>
                        <th>Действия</th>
                    </tr>
        """
        
        for c in clients:
            # Объединяем фамилию и инициалы в одну строку
            full_name = f"{c.last_name} {c.initials}"
            
            html += f"<tr><td>{full_name}</td><td>{c.phone_number}</td>"
            html += f"<td><a href='/details?id={c.phone_number}'>Подробнее</a></td></tr>"
        
        html += "</table></body></html>"
        
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def show_details(self, query):
        # Логика получения полной инфы (В отдельной вкладке)
        # (Чуть позже допишем получение по ID)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(f"<html><body><h1>Детали клиента</h1><p>Query: {query}</p></body></html>".encode("utf-8"))