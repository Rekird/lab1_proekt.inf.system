class Subject:
    def __init__(self):
        self._observers = []
        self._state = None

    def attach(self, observer):
        self._observers.append(observer)

    def detach(self, observer):
        self._observers.remove(observer)

    def notify(self):
        for observer in self._observers:
            observer.update(self._state)


class ClientRepositoryObserver(Subject):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager

    def trigger_update(self):
        self._state = self.manager.get_all()
        self.notify()
