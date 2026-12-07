import html as html_lib


class FormView:
    @staticmethod
    def render(handler, title, action_url, submit_text, data=None, error_msg=None):
        if data is None:
            data = {}

        safe_title = html_lib.escape(str(title), quote=True)
        safe_action = html_lib.escape(str(action_url), quote=True)
        safe_submit = html_lib.escape(str(submit_text), quote=True)
        val_last = html_lib.escape(str(data.get('last_name', '')), quote=True)
        val_first = html_lib.escape(str(data.get('first_name', '')), quote=True)
        val_passport = html_lib.escape(str(data.get('passport_data', '')), quote=True)
        val_phone = html_lib.escape(str(data.get('phone_number', '')), quote=True)

        if error_msg:
            safe_error = html_lib.escape(str(error_msg), quote=True)
            error_html = f"<div class='alert-error'>{safe_error}</div>"
        else:
            error_html = ""

        html = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>{safe_title}</title>
                <style>
                    * {{ box-sizing: border-box; }}
                    body {{
                        font-family: 'Segoe UI', sans-serif;
                        background-color: #f0f2f5;
                        padding: 40px 20px;
                        margin: 0;
                    }}
                    .container {{
                        max-width: 500px;
                        margin: 0 auto;
                        background: #ffffff;
                        padding: 30px;
                        border-radius: 10px;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
                    }}
                    h1 {{ color: #1a1a1a; border-bottom: 2px solid #eaeaea; padding-bottom: 15px; margin-top: 0; }}
                    .form-group {{ margin-bottom: 20px; }}
                    label {{ display: block; font-weight: 600; margin-bottom: 8px; color: #444; }}
                    input {{
                        width: 100%;
                        padding: 12px;
                        border: 1px solid #ccc;
                        border-radius: 6px;
                        font-size: 16px;
                        transition: border-color 0.2s;
                    }}
                    input:focus {{ border-color: #007bff; outline: none; box-shadow: 0 0 5px rgba(0,123,255,0.3); }}
                    input:invalid {{ border-color: #dc3545; }}
                    .alert-error {{
                        background-color: #f8d7da;
                        color: #721c24;
                        padding: 15px;
                        border-radius: 6px;
                        margin-bottom: 20px;
                        border: 1px solid #f5c6cb;
                    }}
                    .btn-submit {{
                        background-color: #007bff;
                        color: white;
                        padding: 12px 20px;
                        border: none;
                        border-radius: 6px;
                        font-size: 16px;
                        font-weight: 600;
                        cursor: pointer;
                        width: 100%;
                    }}
                    .btn-submit:hover {{ background-color: #0056b3; }}
                    .btn-cancel {{
                        display: block;
                        text-align: center;
                        margin-top: 15px;
                        color: #6c757d;
                        text-decoration: none;
                    }}
                    .btn-cancel:hover {{ text-decoration: underline; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>{safe_title}</h1>
                    {error_html}
                    <form method="POST" action="{safe_action}">
                        <div class="form-group">
                            <label>Фамилия</label>
                            <input type="text" name="last_name" value="{val_last}" required
                                   pattern="[А-Яа-яЁёA-Za-z\\-\\s]+" title="Только буквы, пробел и дефис">
                        </div>
                        <div class="form-group">
                            <label>Имя</label>
                            <input type="text" name="first_name" value="{val_first}" required
                                   pattern="[А-Яа-яЁёA-Za-z\\-\\s]+" title="Только буквы, пробел и дефис">
                        </div>
                        <div class="form-group">
                            <label>Паспорт (XXXX XXXXXX)</label>
                            <input type="text" name="passport_data" value="{val_passport}" required
                                   pattern="\\d{{4}}\\s\\d{{6}}" title="Формат: 4 цифры, пробел, 6 цифр">
                        </div>
                        <div class="form-group">
                            <label>Телефон (10 цифр)</label>
                            <input type="text" name="phone_number" value="{val_phone}" required
                                   pattern="[\\+\\d\\s\\(\\)\\-]{{10,16}}" title="Минимум 10 цифр">
                        </div>
                        <button type="submit" class="btn-submit">{safe_submit}</button>
                        <a href="/" class="btn-cancel">Отмена</a>
                    </form>
                </div>
            </body>
        </html>
        """
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))
