import html as html_lib
import urllib.parse
from controllers.main_controller import MainController
from models.pledged_item import PledgedItem


class ItemController:
    repo = None

    @staticmethod
    def do_GET(handler):
        parsed = urllib.parse.urlparse(handler.path)
        if parsed.path == "/items":
            ItemController.show_list(handler)
        elif parsed.path == "/items/add":
            ItemController.render_form(handler, "Добавить залоговый товар", "/items/add", "Сохранить")
        elif parsed.path == "/items/delete":
            params = urllib.parse.parse_qs(parsed.query)
            try:
                item_id = int(params.get("id", [0])[0])
                ItemController.repo.delete(item_id)
                handler.send_response(302)
                handler.send_header("Location", "/items")
                handler.end_headers()
            except ValueError as e:
                ItemController.send_error_html(handler, str(e))
        else:
            handler.send_error(404, "Not Found")

    @staticmethod
    def do_POST(handler):
        parsed = urllib.parse.urlparse(handler.path)
        if parsed.path != "/items/add":
            handler.send_error(404, "Not Found")
            return
        length = int(handler.headers.get("Content-Length", 0))
        params = urllib.parse.parse_qs(handler.rfile.read(length).decode("utf-8"))
        name = params.get("item_name", [""])[0]
        desc = params.get("description", [""])[0]
        val = params.get("app_value", [""])[0]
        try:
            item = PledgedItem(1, name, desc, val)
            ItemController.repo.add(item)
            handler.send_response(302)
            handler.send_header("Location", "/items")
            handler.end_headers()
        except ValueError as e:
            ItemController.render_form(
                handler, "Добавить залоговый товар", "/items/add", "Сохранить",
                {"item_name": name, "description": desc, "app_value": val}, str(e)
            )

    @staticmethod
    def show_list(handler):
        items = ItemController.repo.get_all()
        rows = ""
        for it in items:
            rows += (
                f"<tr><td>{it.item_id}</td>"
                f"<td>{html_lib.escape(it.item_name)}</td>"
                f"<td>{html_lib.escape(it.description)}</td>"
                f"<td>{it.app_value:.2f} ₽</td>"
                f"<td><a class='btn btn-danger' href='/items/delete?id={it.item_id}'>Удалить</a></td></tr>"
            )
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Залоговые товары</title>
        {MainController.get_base_css()}</head><body><div class="container">
        <div class="nav"><a href="/">Клиенты</a> | <a href="/items"><b>Залоговые товары</b></a> | <a href="/contracts">Договоры</a></div>
        <div class="controls">
            <h1 style="margin:0;">Залоговые товары</h1>
            <button type="button" class="btn-add" style="border:none;cursor:pointer;" onclick="openModal('addItemModal')">+ Добавить товар</button>
        </div>
        <table><thead><tr><th>ID</th><th>Название</th><th>Описание</th><th>Оценка</th><th>Действия</th></tr></thead>
        <tbody>{rows}</tbody></table></div>
        <div id="addItemModal" class="modal-backdrop">
            <div class="modal">
                <div class="modal-header">
                    <h2>Добавить залоговый товар</h2>
                    <button type="button" class="btn" onclick="closeModal('addItemModal')">✕</button>
                </div>
                <form method="POST" action="/items/add">
                    <div class="form-group"><label>Название:</label><input name="item_name" required></div>
                    <div class="form-group"><label>Описание:</label><input name="description" required></div>
                    <div class="form-group"><label>Оценочная стоимость (₽):</label><input name="app_value" type="number" step="0.01" min="0.01" required></div>
                    <button class="btn btn-primary" type="submit">Сохранить</button>
                    <button type="button" class="btn" onclick="closeModal('addItemModal')">Отмена</button>
                </form>
            </div>
        </div>
        {MainController.get_modal_script()}
        </body></html>"""
        handler.send_response(200)
        handler.send_header("Content-type", "text/html; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(html.encode("utf-8"))

    @staticmethod
    def render_form(handler, title, action, submit_text, data=None, error_msg=None):
        data = data or {}
        err = f"<p style='color:red;'>{html_lib.escape(error_msg)}</p>" if error_msg else ""
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
        {MainController.get_base_css()}</head><body><div class="container">
        <h1>{title}</h1>{err}
        <form method="POST" action="{action}">
            <label>Название:<br><input name="item_name" value="{html_lib.escape(str(data.get('item_name','')))}"></label><br><br>
            <label>Описание:<br><input name="description" value="{html_lib.escape(str(data.get('description','')))}"></label><br><br>
            <label>Оценочная стоимость (₽):<br><input name="app_value" value="{html_lib.escape(str(data.get('app_value','')))}"></label><br><br>
            <button class="btn btn-primary" type="submit">{submit_text}</button>
            <a class="btn" href="/items">Отмена</a>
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
        handler.wfile.write(f"<html><body><h1>Ошибка</h1><p>{html_lib.escape(msg)}</p><a href='/items'>Назад</a></body></html>".encode("utf-8"))
