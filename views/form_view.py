class FormView:
    """Единый класс окна (представления) для добавления и редактирования."""
    
    @staticmethod
    def render(handler, title, action_url, submit_text, data=None, error_msg=None):
        # Если данных нет, создаем пустой словарь
        if data is None:
            data = {}

        # Достаем значения (если их нет, будет пустая строка)
        val_last = data.get('last_name', '')
        val_first = data.get('first_name', '')
        val_passport = data.get('passport_data', '')
        val_phone = data.get('phone_number', '')

        error_html = f"<div class='error'>{error_msg}</div>" if error_msg else ""

        html = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>{title}</title>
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
                <h1>{title}</h1>
                {error_html}
                <form method="POST" action="{action_url}">
                    <div class="form-group">
                        <label>Фамилия:<br>
                        <input type="text" name="last_name" value="{val_last}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Имя:<br>
                        <input type="text" name="first_name" value="{val_first}" required pattern="[А-Яа-яЁёA-Za-z\\-]+" title="Только буквы и дефис">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Паспорт (XXXX XXXXXX):<br>
                        <input type="text" name="passport_data" value="{val_passport}" required pattern="\\d{{4}}\\s\\d{{6}}" title="Формат: 4 цифры, пробел, 6 цифр">
                        </label>
                    </div>
                    <div class="form-group">
                        <label>Телефон:<br>
                        <input type="text" name="phone_number" value="{val_phone}" required pattern="[\\+\\d\\s\\(\\)\\-]{{10,16}}" title="Минимум 10 цифр">
                        </label>
                    </div>
                    <button type="submit">{submit_text}</button>
                    <a href="/">Отмена</a>
                </form>
            </body>
        </html>
        """
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))