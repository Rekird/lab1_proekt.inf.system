import urllib.parse
from models.client import Client

class AddController:
    manager = None

    @staticmethod
    def do_GET(handler):
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        
        html = """
        <html>
            <head>
                <meta charset="utf-8">
                <title>Добавить клиента</title>
                <style>
                    body { font-family: sans-serif; padding: 20px; }
                    .form-group { margin-bottom: 15px; }
                    input { padding: 5px; width: 300px; }
                    button { padding: 10px 15px; background: green; color: white; border: none; cursor: pointer; }
                    .error { color: red; margin-bottom: 15px; }
                </style>
            </head>
            <body>
                <h1>Добавить нового клиента</h1>
                <form method="POST" action="/add">
                    <div class="form-group"><label>Фамилия:<br><input type="text" name="last_name" required></label></div>
                    <div class="form-group"><label>Имя:<br><input type="text" name="first_name" required></label></div>
                    <div class="form-group"><label>Паспорт (XXXX XXXXXX):<br><input type="text" name="passport_data" required></label></div>
                    <div class="form-group"><label>Телефон (10 цифр):<br><input type="text" name="phone_number" required></label></div>
                    <button type="submit">Сохранить</button>
                    <a href="/" target="_self">Отмена</a>
                </form>
            </body>
        </html>
        """
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def do_POST(handler):
        content_length = int(handler.headers['Content-Length'])
        post_data = handler.rfile.read(content_length).decode('utf-8')
        params = urllib.parse.parse_qs(post_data)

        last_name = params.get('last_name', [''])[0]
        first_name = params.get('first_name', [''])[0]
        passport_data = params.get('passport_data', [''])[0]
        phone_number = params.get('phone_number', [''])[0]

        try:
            new_client = Client(1, last_name, first_name, passport_data, phone_number)
            AddController.manager.add(new_client)
            
            handler.send_response(302)
            handler.send_header('Location', '/')
            handler.end_headers()
            
        except ValueError as e:
            handler.send_response(200)
            handler.send_header("Content-type", "text/html; charset=utf-8")
            handler.end_headers()
            
            error_html = f"""
            <html>
                <head><meta charset="utf-8"><title>Ошибка</title></head>
                <body>
                    <h1>Ошибка валидации</h1>
                    <p class="error" style="color:red">{e}</p>
                    <a href="/add">Вернуться к форме</a>
                </body>
            </html>
            """
            handler.wfile.write(error_html.encode("utf-8"))