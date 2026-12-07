import html as html_lib
import urllib.parse


class DeleteController:
    manager = None
    observer = None

    @staticmethod
    def do_GET(handler):
        query = urllib.parse.urlparse(handler.path).query
        params = urllib.parse.parse_qs(query)

        try:
            client_id = int(params.get('id', [0])[0])
            DeleteController.manager.delete(client_id)
            if DeleteController.observer is not None:
                DeleteController.observer.trigger_update()

            handler.send_response(302)
            handler.send_header('Location', '/')
            handler.end_headers()

        except (ValueError, TypeError) as e:
            safe_error = html_lib.escape(str(e), quote=True)
            handler.send_response(404)
            handler.send_header("Content-type", "text/html; charset=utf-8")
            handler.end_headers()
            body = (
                f"<html><body><h1>Ошибка</h1><p>{safe_error}</p>"
                "<a href='/'>Назад</a></body></html>"
            )
            handler.wfile.write(body.encode("utf-8"))
