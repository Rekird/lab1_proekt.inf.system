import html as html_lib
import urllib.parse
from models.client_rep_decorator import ClientRepositoryFilterSortDecorator


class MainController:
    manager = None
    _latest_clients = None

    @staticmethod
    def update(state):
        MainController._latest_clients = state

    @staticmethod
    def do_GET(handler):
        parsed_path = urllib.parse.urlparse(handler.path)

        if parsed_path.path == "/":
            MainController.show_main_page(handler, parsed_path.query)
        elif parsed_path.path == "/details":
            MainController.show_details(handler, parsed_path.query)
        else:
            handler.send_error(404, "Not Found")

    @staticmethod
    def get_base_css():
        """Общий CSS для всех страниц, чтобы не дублировать код."""
        return """
        <style>
            * { box-sizing: border-box; }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f0f2f5;
                color: #333;
                margin: 0;
                padding: 40px 20px;
            }
            .container {
                max-width: 1000px;
                margin: 0 auto;
                background: #ffffff;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            }
            h1 {
                color: #1a1a1a;
                border-bottom: 2px solid #eaeaea;
                padding-bottom: 15px;
                margin-top: 0;
            }
            a { text-decoration: none; }
            .nav {
                display: flex;
                gap: 15px;
                margin-bottom: 18px;
                padding-bottom: 12px;
                border-bottom: 1px solid #e9ecef;
                font-size: 15px;
            }
            .nav a { color: #007bff; padding: 4px 8px; border-radius: 4px; }
            .nav a:hover { background: #f1f3f5; }
            .controls {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 20px;
                gap: 15px;
                flex-wrap: wrap;
            }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid #e9ecef; }
            th { background-color: #f8f9fa; font-weight: 600; color: #495057; }
            tr:hover { background-color: #f8f9fa; }
            .btn {
                display: inline-block;
                padding: 8px 14px;
                border-radius: 5px;
                font-size: 14px;
                cursor: pointer;
                border: 1px solid #ced4da;
                background: #fff;
                color: #333;
            }
            .btn-primary { background: #007bff; color: #fff; border-color: #007bff; }
            .btn-primary:hover { background: #0069d9; }
            .btn-danger { background: #dc3545; color: #fff; border-color: #dc3545; }
            .btn-danger:hover { background: #c82333; }
            .btn-add {
                background-color: #28a745;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: 600;
            }
            .btn-add:hover { background-color: #218838; }
            .modal-backdrop {
                display: none;
                position: fixed;
                inset: 0;
                background: rgba(0,0,0,0.45);
                z-index: 1000;
                align-items: center;
                justify-content: center;
            }
            .modal-backdrop.open { display: flex; }
            .modal {
                background: #fff;
                border-radius: 8px;
                padding: 24px;
                width: 100%;
                max-width: 480px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                max-height: 90vh;
                overflow-y: auto;
            }
            .modal-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 16px;
            }
            .modal-header h2 { margin: 0; font-size: 20px; }
            .form-group { margin-bottom: 12px; }
            .form-group label { display: block; font-weight: 600; margin-bottom: 4px; font-size: 14px; }
            .form-group input, .form-group select {
                width: 100%;
                padding: 8px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 14px;
            }
        </style>
        """

    @staticmethod
    def get_modal_script():
        return """
        <script>
            function openModal(id) {
                document.getElementById(id).classList.add('open');
            }
            function closeModal(id) {
                document.getElementById(id).classList.remove('open');
            }
            window.addEventListener('click', function(e) {
                if (e.target.classList.contains('modal-backdrop')) {
                    e.target.classList.remove('open');
                }
            });
        </script>
        """

    @staticmethod
    def show_main_page(handler, query=""):
        params = urllib.parse.parse_qs(query)
        filter_val = params.get('filter', [''])[0]
        sort_val = params.get('sort', [''])[0]

        if filter_val or sort_val:
            repo = ClientRepositoryFilterSortDecorator(MainController.manager)
            filter_by = {"last_name": filter_val} if filter_val else None
            sort_by = sort_val if sort_val else None
            clients = repo.get_k_n_short_list(100, 1, filter_by=filter_by, sort_by=sort_by)
        else:
            clients = MainController.manager.get_k_n_short_list(100, 1)

        safe_filter = html_lib.escape(filter_val, quote=True)
        sel_last = "selected" if sort_val == "last_name" else ""
        sel_id = "selected" if sort_val == "client_id" else ""

        html = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>Список клиентов</title>
                {MainController.get_base_css()}
                <style>
                    .toolbar {{
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        margin-bottom: 20px;
                        gap: 15px;
                        flex-wrap: wrap;
                    }}
                    .search-form {{
                        display: flex;
                        gap: 10px;
                        align-items: center;
                        background: #f8f9fa;
                        padding: 10px 15px;
                        border-radius: 6px;
                        border: 1px solid #e9ecef;
                    }}
                    .search-form input, .search-form select {{
                        padding: 8px 12px;
                        border: 1px solid #ced4da;
                        border-radius: 4px;
                        font-size: 14px;
                    }}
                    .btn-add {{
                        background-color: #28a745;
                        color: white;
                        padding: 10px 20px;
                        border-radius: 5px;
                        font-weight: 600;
                        transition: background 0.2s;
                    }}
                    .btn-add:hover {{ background-color: #218838; }}
                    .nav {{
                        display: flex;
                        gap: 15px;
                        margin-bottom: 18px;
                        padding-bottom: 12px;
                        border-bottom: 1px solid #e9ecef;
                        font-size: 15px;
                    }}
                    .nav a {{
                        color: #007bff;
                        text-decoration: none;
                        padding: 4px 8px;
                        border-radius: 4px;
                    }}
                    .nav a:hover {{ background: #f1f3f5; }}
                    .btn {{
                        display: inline-block;
                        padding: 8px 14px;
                        border-radius: 5px;
                        text-decoration: none;
                        font-size: 14px;
                        cursor: pointer;
                        border: 1px solid #ced4da;
                        background: #fff;
                        color: #333;
                    }}
                    .btn-primary {{ background: #007bff; color: #fff; border-color: #007bff; }}
                    .btn-primary:hover {{ background: #0069d9; }}
                    .btn-danger {{ background: #dc3545; color: #fff; border-color: #dc3545; }}
                    .btn-danger:hover {{ background: #c82333; }}
                    .modal-backdrop {{
                        display: none;
                        position: fixed;
                        inset: 0;
                        background: rgba(0,0,0,0.45);
                        z-index: 1000;
                        align-items: center;
                        justify-content: center;
                    }}
                    .modal-backdrop.open {{ display: flex; }}
                    .modal {{
                        background: #fff;
                        border-radius: 8px;
                        padding: 24px;
                        width: 100%;
                        max-width: 480px;
                        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                        max-height: 90vh;
                        overflow-y: auto;
                    }}
                    .modal-header {{
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        margin-bottom: 16px;
                    }}
                    .modal-header h2 {{ margin: 0; font-size: 20px; }}
                    .form-group {{ margin-bottom: 12px; }}
                    .form-group label {{ display: block; font-weight: 600; margin-bottom: 4px; font-size: 14px; }}
                    .form-group input, .form-group select {{
                        width: 100%;
                        padding: 8px 10px;
                        border: 1px solid #ced4da;
                        border-radius: 4px;
                        font-size: 14px;
                    }}
                    .btn-search {{
                        background-color: #007bff;
                        color: white;
                        border: none;
                        padding: 8px 15px;
                        border-radius: 4px;
                        cursor: pointer;
                    }}
                    .btn-search:hover {{ background-color: #0056b3; }}

                    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
                    th {{
                        background-color: #343a40;
                        color: white;
                        padding: 12px 15px;
                        text-align: left;
                        font-weight: 600;
                    }}
                    td {{
                        padding: 12px 15px;
                        border-bottom: 1px solid #e9ecef;
                        vertical-align: middle;
                    }}
                    tr:nth-child(even) {{ background-color: #f8f9fa; }}
                    tr:hover {{ background-color: #e2e6ea; }}

                    .actions a {{ margin-right: 10px; font-weight: 500; font-size: 14px; }}
                    .link-info {{ color: #17a2b8; }}
                    .link-edit {{ color: #007bff; }}
                    .link-delete {{ color: #dc3545; }}
                    .actions a:hover {{ text-decoration: underline; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="nav"><a href="/"><b>Клиенты</b></a> | <a href="/items">Залоговые товары</a> | <a href="/contracts">Договоры</a></div>
                    <h1>Управление клиентами</h1>

                    <div class="toolbar">
                        <button type="button" class="btn-add" style="border:none;cursor:pointer;" onclick="openModal('addClientModal')">+ Добавить клиента</button>

                        <form method="GET" action="/" class="search-form">
                            <input type="text" name="filter" value="{safe_filter}" placeholder="Поиск по фамилии...">
                            <select name="sort">
                                <option value="">Сортировка</option>
                                <option value="last_name" {sel_last}>По фамилии</option>
                                <option value="client_id" {sel_id}>По ID</option>
                            </select>
                            <button type="submit" class="btn-search">Найти</button>
                            <a href="/" style="color: #6c757d; font-size: 14px;">Сброс</a>
                        </form>
                    </div>

                    <table>
                        <thead>
                            <tr>
                                <th>Клиент</th>
                                <th>Телефон</th>
                                <th style="width: 250px;">Действия</th>
                            </tr>
                        </thead>
                        <tbody>
        """

        for c in clients:
            safe_last = html_lib.escape(str(c.last_name), quote=True)
            safe_initials = html_lib.escape(str(c.initials), quote=True)
            safe_phone = html_lib.escape(str(c.phone_number), quote=True)
            html += f"""
            <tr>
                <td><strong>{safe_last}</strong> {safe_initials}</td>
                <td>{safe_phone}</td>
                <td class="actions">
                    <a href='/details?id={c.client_id}' class='link-info'>Просмотр</a>
                    <a href='/edit?id={c.client_id}' class='link-edit'>Изменить</a>
                    <a href='/delete?id={c.client_id}'
                       onclick="return confirm('Удалить клиента?');"
                       class='link-delete'>Удалить</a>
                </td>
            </tr>
            """

        if not clients:
            html += (
                "<tr><td colspan='3' style='text-align:center; color:#888;'>"
                "Нет данных для отображения</td></tr>"
            )

        html += """
                        </tbody>
                    </table>
                </div>
            <div id="addClientModal" class="modal-backdrop">
                <div class="modal">
                    <div class="modal-header">
                        <h2>Добавить клиента</h2>
                        <button type="button" class="btn" onclick="closeModal('addClientModal')">✕</button>
                    </div>
                    <form method="POST" action="/add">
                        <div class="form-group"><label>Фамилия:</label><input name="last_name" required></div>
                        <div class="form-group"><label>Имя:</label><input name="first_name" required></div>
                        <div class="form-group"><label>Паспортные данные (XXXX XXXXXX):</label><input name="passport_data" pattern="[0-9]{4} [0-9]{6}" title="Формат: XXXX XXXXXX (серия и номер через пробел)" required></div>
                        <div class="form-group"><label>Телефон:</label><input name="phone_number" pattern="[\+\d\s\-\(\)]{7,20}" title="Введите корректный номер телефона (от 7 до 20 символов)" required></div>
                        <button type="submit" class="btn btn-primary">Сохранить</button>
                        <button type="button" class="btn" onclick="closeModal('addClientModal')">Отмена</button>
                    </form>
                </div>
            </div>
            """ + MainController.get_modal_script() + """
            </body>
        </html>
        """

        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def show_details(handler, query):
        params = urllib.parse.parse_qs(query)

        try:
            client_id = int(params.get('id', [0])[0])
            client = MainController.manager.get_by_id(client_id)
            safe_last = html_lib.escape(str(client.last_name), quote=True)
            safe_first = html_lib.escape(str(client.first_name), quote=True)
            safe_passport = html_lib.escape(str(client.passport_data), quote=True)
            safe_phone = html_lib.escape(str(client.phone_number), quote=True)

            html = f"""
            <html>
                <head>
                    <meta charset="utf-8">
                    <title>Детали клиента</title>
                    {MainController.get_base_css()}
                    <style>
                        .info-grid {{
                            display: grid;
                            grid-template-columns: 150px 1fr;
                            gap: 15px;
                            margin-top: 20px;
                        }}
                        .label {{ font-weight: bold; color: #555; }}
                        .value {{ color: #111; }}
                        .btn-back {{
                            display: inline-block;
                            margin-top: 30px;
                            padding: 10px 20px;
                            background: #6c757d;
                            color: white;
                            border-radius: 5px;
                        }}
                    </style>
                </head>
                <body>
                    <div class="container" style="max-width: 600px;">
                        <h1>Клиент #{client.client_id}</h1>
                        <div class="info-grid">
                            <div class="label">Фамилия:</div> <div class="value">{safe_last}</div>
                            <div class="label">Имя:</div> <div class="value">{safe_first}</div>
                            <div class="label">Паспорт:</div> <div class="value">{safe_passport}</div>
                            <div class="label">Телефон:</div> <div class="value">{safe_phone}</div>
                        </div>
                        <a href="/" class="btn-back">← Вернуться к списку</a>
                    </div>
                <div id="addClientModal" class="modal-backdrop">
                <div class="modal">
                    <div class="modal-header">
                        <h2>Добавить клиента</h2>
                        <button type="button" class="btn" onclick="closeModal('addClientModal')">✕</button>
                    </div>
                    <form method="POST" action="/add">
                        <div class="form-group"><label>Фамилия:</label><input name="last_name" required></div>
                        <div class="form-group"><label>Имя:</label><input name="first_name" required></div>
                        <div class="form-group"><label>Паспортные данные (XXXX XXXXXX):</label><input name="passport_data" pattern="[0-9]{4} [0-9]{6}" title="Формат: XXXX XXXXXX (серия и номер через пробел)" required></div>
                        <div class="form-group"><label>Телефон:</label><input name="phone_number" pattern="[\+\d\s\-\(\)]{7,20}" title="Введите корректный номер телефона (от 7 до 20 символов)" required></div>
                        <button type="submit" class="btn btn-primary">Сохранить</button>
                        <button type="button" class="btn" onclick="closeModal('addClientModal')">Отмена</button>
                    </form>
                </div>
            </div>
            """ + MainController.get_modal_script() + """
            </body>
            </html>
            """
            handler.send_response(200)
            handler.send_header("Content-type", "text/html; charset=utf-8")
            handler.end_headers()
            handler.wfile.write(html.encode("utf-8"))
        except (ValueError, TypeError):
            handler.send_error(404, "Клиент не найден")
