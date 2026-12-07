import html as html_lib
import urllib.parse
from controllers.main_controller import MainController
from models.contract import Contract


class ContractController:
    repo = None
    client_manager = None
    item_repo = None

    @staticmethod
    def do_GET(handler):
        parsed = urllib.parse.urlparse(handler.path)
        if parsed.path == "/contracts":
            ContractController.show_list(handler)
        elif parsed.path == "/contracts/add":
            ContractController.render_form(handler, "Оформить договор", "/contracts/add", "Оформить")
        elif parsed.path == "/contracts/confiscate":
            params = urllib.parse.parse_qs(parsed.query)
            try:
                cid = int(params.get("id", [0])[0])
                contract = ContractController.repo.get_by_id(cid)
                contract.confiscate()
                ContractController.repo.update(cid, contract)
                handler.send_response(302)
                handler.send_header("Location", "/contracts")
                handler.end_headers()
            except ValueError as e:
                ContractController.send_error_html(handler, str(e))
        elif parsed.path == "/contracts/delete":
            params = urllib.parse.parse_qs(parsed.query)
            try:
                cid = int(params.get("id", [0])[0])
                ContractController.repo.delete(cid)
                handler.send_response(302)
                handler.send_header("Location", "/contracts")
                handler.end_headers()
            except ValueError as e:
                ContractController.send_error_html(handler, str(e))
        else:
            handler.send_error(404, "Not Found")

    @staticmethod
    def do_POST(handler):
        parsed = urllib.parse.urlparse(handler.path)
        if parsed.path != "/contracts/add":
            handler.send_error(404, "Not Found")
            return
        length = int(handler.headers.get("Content-Length", 0))
        params = urllib.parse.parse_qs(handler.rfile.read(length).decode("utf-8"))
        client_id = params.get("client_id", [""])[0]
        item_id = params.get("item_id", [""])[0]
        loan_amount = params.get("loan_amount", [""])[0]
        commission = params.get("commission", [""])[0]
        due_date = params.get("due_date", [""])[0]
        try:
            cid_int = int(client_id)
            iid_int = int(item_id)
            ContractController.client_manager.get_by_id(cid_int)
            ContractController.item_repo.get_by_id(iid_int)
            contract = Contract(1, cid_int, iid_int, loan_amount, commission, due_date, False)
            ContractController.repo.add(contract)
            handler.send_response(302)
            handler.send_header("Location", "/contracts")
            handler.end_headers()
        except ValueError as e:
            ContractController.render_form(
                handler, "Оформить договор", "/contracts/add", "Оформить",
                {
                    "client_id": client_id, "item_id": item_id,
                    "loan_amount": loan_amount, "commission": commission, "due_date": due_date,
                },
                str(e),
            )

    @staticmethod
    def show_list(handler):
        contracts = ContractController.repo.get_all()
        clients_map = {c.client_id: f"{c.last_name} {c.first_name}" for c in ContractController.client_manager.get_all()}
        items_map = {i.item_id: i.item_name for i in ContractController.item_repo.get_all()}
        rows = ""
        for c in contracts:
            client_label = html_lib.escape(clients_map.get(c.client_id, f"ID {c.client_id}"))
            item_label = html_lib.escape(items_map.get(c.item_id, f"ID {c.item_id}"))
            if c.is_confiscated:
                status = "<span style='color:red;font-weight:bold;'>В собственности ломбарда</span>"
                action = ""
            elif c.is_overdue():
                status = f"<span style='color:orange;font-weight:bold;'>Просрочен ({c.due_date})</span>"
                action = f"<a class='btn btn-primary' href='/contracts/confiscate?id={c.contract_id}'>Конфисковать</a> "
            else:
                status = f"Активен до {c.due_date}"
                action = f"<a class='btn btn-primary' href='/contracts/confiscate?id={c.contract_id}'>Конфисковать</a> "
            rows += (
                f"<tr><td>{c.contract_id}</td><td>{client_label}</td><td>{item_label}</td>"
                f"<td>{c.loan_amount:.2f} ₽</td><td>{c.commission:.2f} ₽</td>"
                f"<td>{c.total_repayment():.2f} ₽</td><td>{status}</td>"
                f"<td>{action}<a class='btn btn-danger' href='/contracts/delete?id={c.contract_id}'>Удалить</a></td></tr>"
            )
        clients = ContractController.client_manager.get_all()
        items = ContractController.item_repo.get_all()
        client_opts = "".join(
            f"<option value='{c.client_id}'>[{c.client_id}] {html_lib.escape(c.last_name)} {html_lib.escape(c.first_name)} ({html_lib.escape(c.phone_number)})</option>"
            for c in clients
        )
        item_opts = "".join(
            f"<option value='{i.item_id}'>[{i.item_id}] {html_lib.escape(i.item_name)} (оценка: {i.app_value:.2f} ₽)</option>"
            for i in items
        )
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Договоры залога</title>
        {MainController.get_base_css()}</head><body><div class="container">
        <div class="nav"><a href="/">Клиенты</a> | <a href="/items">Залоговые товары</a> | <a href="/contracts"><b>Договоры</b></a></div>
        <div class="controls">
            <h1 style="margin:0;">Договоры залога (Ломбард)</h1>
            <button type="button" class="btn-add" style="border:none;cursor:pointer;" onclick="openModal('addContractModal')">+ Оформить договор</button>
        </div>
        <table><thead><tr><th>ID</th><th>Клиент</th><th>Залоговый товар</th><th>Выдано</th><th>Комиссия</th><th>К возврату</th><th>Статус</th><th>Действия</th></tr></thead>
        <tbody>{rows}</tbody></table></div>

        <div id="addContractModal" class="modal-backdrop">
            <div class="modal">
                <div class="modal-header">
                    <h2>Оформить договор</h2>
                    <button type="button" class="btn" onclick="closeModal('addContractModal')">✕</button>
                </div>
                <form method="POST" action="/contracts/add">
                    <div class="form-group">
                        <label>Клиент:</label>
                        <div style="display:flex;gap:8px;">
                            <select name="client_id" required>{client_opts}</select>
                            <button type="button" class="btn" onclick="openModal('quickClientModal')">+ Новый</button>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Залоговый товар:</label>
                        <div style="display:flex;gap:8px;">
                            <select name="item_id" required>{item_opts}</select>
                            <button type="button" class="btn" onclick="openModal('quickItemModal')">+ Новый</button>
                        </div>
                    </div>
                    <div class="form-group"><label>Сумма выдачи (₽):</label><input name="loan_amount" type="number" step="0.01" min="0.01" required></div>
                    <div class="form-group"><label>Комиссионные (₽):</label><input name="commission" type="number" step="0.01" min="0" required></div>
                    <div class="form-group"><label>Срок возврата:</label><input type="date" name="due_date" required></div>
                    <button class="btn btn-primary" type="submit">Оформить</button>
                    <button type="button" class="btn" onclick="closeModal('addContractModal')">Отмена</button>
                </form>
            </div>
        </div>

        <div id="quickClientModal" class="modal-backdrop">
            <div class="modal">
                <div class="modal-header">
                    <h2>Новый клиент</h2>
                    <button type="button" class="btn" onclick="closeModal('quickClientModal')">✕</button>
                </div>
                <form onsubmit="submitQuickForm(event, '/add', 'quickClientModal')">
                    <div class="form-error" style="color:#dc3545;margin-bottom:10px;font-size:14px;"></div>
                    <div class="form-group"><label>Фамилия:</label><input name="last_name" required></div>
                    <div class="form-group"><label>Имя:</label><input name="first_name" required></div>
                    <div class="form-group"><label>Паспортные данные (XXXX XXXXXX):</label><input name="passport_data" pattern="[0-9]{4} [0-9]{6}" title="Формат: XXXX XXXXXX (серия и номер через пробел)" required></div>
                    <div class="form-group"><label>Телефон:</label><input name="phone_number" pattern="[\+\d\s\-\(\)]{7,20}" title="Введите корректный номер телефона" required></div>
                    <button class="btn btn-primary" type="submit">Создать клиента</button>
                    <button type="button" class="btn" onclick="closeModal('quickClientModal')">Отмена</button>
                </form>
            </div>
        </div>

        <div id="quickItemModal" class="modal-backdrop">
            <div class="modal">
                <div class="modal-header">
                    <h2>Новый залоговый товар</h2>
                    <button type="button" class="btn" onclick="closeModal('quickItemModal')">✕</button>
                </div>
                <form onsubmit="submitQuickForm(event, '/items/add', 'quickItemModal')">
                    <div class="form-error" style="color:#dc3545;margin-bottom:10px;font-size:14px;"></div>
                    <div class="form-group"><label>Название:</label><input name="item_name" required></div>
                    <div class="form-group"><label>Описание:</label><input name="description" required></div>
                    <div class="form-group"><label>Оценочная стоимость (₽):</label><input name="app_value" type="number" step="0.01" min="0.01" required></div>
                    <button class="btn btn-primary" type="submit">Создать товар</button>
                    <button type="button" class="btn" onclick="closeModal('quickItemModal')">Отмена</button>
                </form>
            </div>
        </div>

        {MainController.get_modal_script()}
        <script>
            async function submitQuickForm(e, url, modalId) {{
                e.preventDefault();
                const errBox = e.target.querySelector('.form-error');
                if (errBox) errBox.textContent = '';
                const formData = new URLSearchParams(new FormData(e.target));
                const res = await fetch(url, {{ method: 'POST', body: formData }});
                const text = await res.text();
                if (!res.ok || text.includes('color:red') || text.includes('Ошибка')) {{
                    if (errBox) errBox.textContent = 'Проверьте корректность введённых данных.';
                    return;
                }}
                closeModal(modalId);
                window.location.href = '/contracts?open=add';
            }}
            if (new URLSearchParams(window.location.search).get('open') === 'add') {{
                openModal('addContractModal');
            }}
        </script>
        </body></html>"""
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def render_form(handler, title, action, submit_text, data=None, error_msg=None):
        data = data or {}
        err = f"<p style='color:red;'>{html_lib.escape(error_msg)}</p>" if error_msg else ""
        clients = ContractController.client_manager.get_all()
        items = ContractController.item_repo.get_all()
        client_opts = "".join(
            f"<option value='{c.client_id}' {'selected' if str(c.client_id) == str(data.get('client_id', '')) else ''}>"
            f"[{c.client_id}] {html_lib.escape(c.last_name)} {html_lib.escape(c.first_name)} ({html_lib.escape(c.phone_number)})</option>"
            for c in clients
        )
        item_opts = "".join(
            f"<option value='{i.item_id}' {'selected' if str(i.item_id) == str(data.get('item_id', '')) else ''}>"
            f"[{i.item_id}] {html_lib.escape(i.item_name)} (оценка: {i.app_value:.2f} ₽)</option>"
            for i in items
        )
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
        {MainController.get_base_css()}</head><body><div class="container">
        <div class="nav"><a href="/">Клиенты</a> | <a href="/items">Залоговые товары</a> | <a href="/contracts"><b>Договоры</b></a></div>
        <h1>{title}</h1>{err}
        <form method="POST" action="{action}">
            <label>Клиент:<br><select name="client_id">{client_opts}</select></label><br><br>
            <label>Залоговый товар:<br><select name="item_id">{item_opts}</select></label><br><br>
            <label>Сумма выдачи (₽):<br><input name="loan_amount" value="{html_lib.escape(str(data.get('loan_amount','')))}"></label><br><br>
            <label>Комиссионные (₽):<br><input name="commission" value="{html_lib.escape(str(data.get('commission','')))}"></label><br><br>
            <label>Срок возврата:<br><input type="date" name="due_date" value="{html_lib.escape(str(data.get('due_date','')))}"></label><br><br>
            <button class="btn btn-primary" type="submit">{submit_text}</button>
            <a class="btn" href="/contracts">Отмена</a>
        </form></div></body></html>"""
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def send_error_html(handler, msg):
        handler.send_response(404)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(f"<html><body><h1>Ошибка</h1><p>{html_lib.escape(msg)}</p><a href='/contracts'>Назад</a></body></html>".encode("utf-8"))
