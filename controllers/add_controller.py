import urllib.parse
from models.client import Client

class AddController:
    manager = None

    @staticmethod
    def do_GET(handler):
        AddController.render_form(handler)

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
            # Валидация через модель Client
            new_client = Client(1, last_name, first_name, passport_data, phone_number)
            AddController.manager.add(new_client)
            
            # Редирект на главную (в этом же окне)
            handler.send_response(302)
            handler.send_header('Location', '/')
            handler.end_headers()
            
        except ValueError as e:
            # При ошибке показываем форму заново с введенными данными
            AddController.render_form(handler, params, str(e))

    @staticmethod
    def render_form(handler, params=None, error_msg=None):
        if params is None:
            params = {}

        val_last = params.get('last_name', [''])[0]
        val_first = params.get('first_name', [''])[0]
        val_passport = params.get('passport_data', [''])[0]
        val_phone = params.get('phone_number', [''])[0]

        error_html = f"<div class='error'>{error_msg}</div>" if error_msg else ""

        html = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>Добавить клиента</title>
                <style>
                    body {{ font-family: sans-serif; padding: 20px; }}
                    .form-group {{ margin-bottom: 15px; }}
                    input {{ padding: 5px; width: 300px; }}
                    input:invalid {{ border: 2px solid red; }}
                    button {{ padding: 10px 15px; background: green; color: white; border: none; cursor: pointer; border-radius: 3px; }}
                    .error {{ color: white; background: red; padding: 10px; margin-bottom: 15px; border-radius: 5px; }}
                    a {{ text-decoration: none; color: gray; margin-left: 15px; }}
                </style>
            </head>
            <body>
                <h1>Добавить нового клиента</h1>
                {error_html}
                <form method="POST" action="/add">
                    <div class="form-group">
                        <label>Фамилия (только буквы):<br>
                        <input type="text" name="last_name" value="{val_last}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Имя (только буквы):<br>
                        <input type="text" name="first_name" value="{val_first}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Паспорт (XXXX XXXXXX):<br>
                        <input type="text" name="passport_data" value="{val_passport}" required pattern="\\d{{4}}\\s\\d{{6}}" title="Формат: 4 цифры, пробел, 6 цифр">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Телефон (от 10 цифр):<br>
                        <input type="text" name="phone_number" value="{val_phone}" required pattern="[\\+\\d\\s\\(\\)\\-]{{10,16}}" title="Минимум 10 цифр">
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