import urllib.parse
from models.client import Client
from views.form_view import FormView


class AddController:
    manager = None
    observer = None

    @staticmethod
    def do_GET(handler):
        FormView.render(
            handler,
            title="Добавить клиента",
            action_url="/add",
            submit_text="Сохранить"
        )

    @staticmethod
    def do_POST(handler):
        content_length = int(handler.headers.get('Content-Length', 0))
        post_data = handler.rfile.read(content_length).decode('utf-8')
        params = urllib.parse.parse_qs(post_data)

        last_name = params.get('last_name', [''])[0]
        first_name = params.get('first_name', [''])[0]
        passport_data = params.get('passport_data', [''])[0]
        phone_number = params.get('phone_number', [''])[0]

        try:
            new_client = Client(1, last_name, first_name, passport_data, phone_number)
            AddController.manager.add(new_client)
            if AddController.observer is not None:
                AddController.observer.trigger_update()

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
                title="Добавить клиента",
                action_url="/add",
                submit_text="Сохранить",
                data=client_data,
                error_msg=str(e)
            )
