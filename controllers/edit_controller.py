import urllib.parse
from models.client import Client

class EditController:
    manager = None

    @staticmethod
    def do_GET(handler):
        query = urllib.parse.urlparse(handler.path).query
        params = urllib.parse.parse_qs(query)
        
        try:
            client_id = int(params.get('id', [0])[0])
            client = EditController.manager.get_by_id(client_id)
            
            client_data = {
                "client_id": client.client_id,
                "last_name": client.last_name,
                "first_name": client.first_name,
                "passport_data": client.passport_data,
                "phone_number": client.phone_number
            }
            EditController.render_form(handler, client_data)
            
        except (ValueError, TypeError):
            handler.send_error(404, "Клиент не найден")

    @staticmethod
    def do_POST(handler):
        query = urllib.parse.urlparse(handler.path).query
        client_id = int(urllib.parse.parse_qs(query).get('id', [0])[0])
        
        content_length = int(handler.headers['Content-Length'])
        post_data = handler.rfile.read(content_length).decode('utf-8')
        params = urllib.parse.parse_qs(post_data)

        last_name = params.get('last_name', [''])[0]
        first_name = params.get('first_name', [''])[0]
        passport_data = params.get('passport_data', [''])[0]
        phone_number = params.get('phone_number', [''])[0]

        try:
            new_client = Client(client_id, last_name, first_name, passport_data, phone_number)
            EditController.manager.update(client_id, new_client)
            
            handler.send_response(302)
            handler.send_header('Location', '/')
            handler.end_headers()
            
        except ValueError as e:
            client_data = {
                "client_id": client_id,
                "last_name": last_name,
                "first_name": first_name,
                "passport_data": passport_data,
                "phone_number": phone_number
            }
            EditController.render_form(handler, client_data, str(e))

    @staticmethod
    def render_form(handler, data, error_msg=None):
        error_html = f"<div class='error'>{error_msg}</div>" if error_msg else ""

        html = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>Редактировать клиента</title>
                <style>
                    body {{ font-family: sans-serif; padding: 20px; }}
                    .form-group {{ margin-bottom: 15px; }}
                    input {{ padding: 5px; width: 300px; }}
                    input:invalid {{ border: 2px solid red; }}
                    button {{ padding: 10px 15px; background: #007bff; color: white; border: none; cursor: pointer; border-radius: 3px; }}
                    .error {{ color: white; background: red; padding: 10px; margin-bottom: 15px; border-radius: 5px; }}
                    a {{ text-decoration: none; color: gray; margin-left: 15px; }}
                </style>
            </head>
            <body>
                <h1>Редактировать клиента #{data['client_id']}</h1>
                {error_html}
                <form method="POST" action="/edit?id={data['client_id']}">
                    <div class="form-group">
                        <label>Фамилия:<br>
                        <input type="text" name="last_name" value="{data['last_name']}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Имя:<br>
                        <input type="text" name="first_name" value="{data['first_name']}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Паспорт (XXXX XXXXXX):<br>
                        <input type="text" name="passport_data" value="{data['passport_data']}" required pattern="\\d{{4}}\\s\\d{{6}}" title="Формат: 4 цифры, пробел, 6 цифр">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Телефон:<br>
                        <input type="text" name="phone_number" value="{data['phone_number']}" required pattern="[\\+\\d\\s\\(\\)\\-]{{10,16}}" title="Минимум 10 цифр">
                        </label>
                    </div>
                    <button type="submit">Сохранить</button>
                    <a href="/">Отмена</a>
                </form>
            </body>
        </html>
        """
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))