import urllib.parse
from models.client import Client
from views.form_view import FormView


class EditController:
    manager = None
    observer = None

    @staticmethod
    def do_GET(handler):
        query = urllib.parse.urlparse(handler.path).query
        params = urllib.parse.parse_qs(query)

        try:
            client_id = int(params.get('id', [0])[0])
            client = EditController.manager.get_by_id(client_id)

            client_data = {
                "last_name": client.last_name,
                "first_name": client.first_name,
                "passport_data": client.passport_data,
                "phone_number": client.phone_number
            }

            FormView.render(
                handler,
                title=f"Редактировать клиента #{client_id}",
                action_url=f"/edit?id={client_id}",
                submit_text="Обновить",
                data=client_data
            )

        except (ValueError, TypeError):
            handler.send_error(404, "Клиент не найден")

    @staticmethod
    def do_POST(handler):
        query = urllib.parse.urlparse(handler.path).query
        try:
            client_id = int(urllib.parse.parse_qs(query).get('id', [0])[0])
        except (ValueError, TypeError):
            handler.send_error(404, "Клиент не найден")
            return

        content_length = int(handler.headers.get('Content-Length', 0))
        post_data = handler.rfile.read(content_length).decode('utf-8')
        params = urllib.parse.parse_qs(post_data)

        last_name = params.get('last_name', [''])[0]
        first_name = params.get('first_name', [''])[0]
        passport_data = params.get('passport_data', [''])[0]
        phone_number = params.get('phone_number', [''])[0]

        try:
            new_client = Client(client_id, last_name, first_name, passport_data, phone_number)
            EditController.manager.update(client_id, new_client)
            if EditController.observer is not None:
                EditController.observer.trigger_update()

            handler.send_response(302)
            handler.send_header('Location', '/')
            handler.end_headers()

        except ValueError as e:
            client_data = {
                "last_name": last_name,
                "first_name": first_name,
                "passport_data": passport_data,
                "phone_number": phone_number
            }
            FormView.render(
                handler,
                title=f"Редактировать клиента #{client_id}",
                action_url=f"/edit?id={client_id}",
                submit_text="Обновить",
                data=client_data,
                error_msg=str(e)
            )
