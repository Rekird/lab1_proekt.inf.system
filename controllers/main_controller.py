import urllib.parse

class MainController:
    manager = None

    @staticmethod
    def do_GET(handler):
        parsed_path = urllib.parse.urlparse(handler.path)
        
        if parsed_path.path == "/":
            MainController.show_main_page(handler)
        elif parsed_path.path == "/details":
            MainController.show_details(handler, parsed_path.query)
        else:
            handler.send_error(404, "Not Found")

    @staticmethod
    def show_main_page(handler):
        clients = MainController.manager.get_k_n_short_list(100, 1)
        
        html = """
        <html>
            <head>
                <meta charset="utf-8">
                <title>Клиенты</title>
                <style>
                    table { border-collapse: collapse; width: 60%; margin-top: 10px; }
                    th, td { border: 1px solid black; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                    .btn { display: inline-block; padding: 10px; background: green; color: white; text-decoration: none; border-radius: 5px; }
                </style>
            </head>
            <body>
                <h1>Список клиентов</h1>
                <!-- Убрали target="_blank", форма откроется в этом же окне -->
                <a href="/add" class="btn">+ Добавить клиента</a>
                <table>
                    <tr>
                        <th>Клиент</th>
                        <th>Телефон</th>
                        <th>Действия</th>
                    </tr>
        """
        
        for c in clients:
            full_name = f"{c.last_name} {c.initials}"
            html += f"<tr><td>{full_name}</td><td>{c.phone_number}</td>"
            html += f"<td>"
            html += f"<a href='/details?id={c.client_id}'>Подробнее</a> | "
            html += f"<a href='/edit?id={c.client_id}' style='color: blue;'>Редактировать</a>"
            html += f"</td></tr>"
        
        html += "</table></body></html>"
        
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def show_details(handler, query):
        # Получаем ID клиента из запроса
        params = urllib.parse.parse_qs(query)
        client_id = int(params.get('id', [0])[0])
        
        try:
            # Запрашиваем полную информацию у менеджера
            client = MainController.manager.get_by_id(client_id)
            
            html = f"""
            <html>
                <head>
                    <meta charset="utf-8">
                    <title>Детали клиента</title>
                    <style>
                        body {{ font-family: sans-serif; padding: 20px; }}
                        .card {{ border: 1px solid #ccc; padding: 20px; width: 300px; border-radius: 5px; }}
                    </style>
                </head>
                <body>
                    <h1>Клиент #{client.client_id}</h1>
                    <div class="card">
                        <p><b>Фамилия:</b> {client.last_name}</p>
                        <p><b>Имя:</b> {client.first_name}</p>
                        <p><b>Паспорт:</b> {client.passport_data}</p>
                        <p><b>Телефон:</b> {client.phone_number}</p>
                    </div>
                    <br>
                    <a href="/">← Назад к списку</a>
                </body>
            </html>
            """
            handler.send_response(200)
            handler.send_header("Content-type", "text/html; charset=utf-8")
            handler.end_headers()
            handler.wfile.write(html.encode("utf-8"))
        except ValueError:
            handler.send_error(404, "Клиент не найден")