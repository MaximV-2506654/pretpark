from collections.abc import Callable
from datetime import date, datetime


class Beurtenregister:
    def __init__(self):
        self._gezien: set[tuple[date, str]] = set()

    def get_aantal_beurten(self) -> int:
        return len(self._gezien)

    def is_gebruikt(self, bezoeker_id: str, dag: date) -> bool:
        return (dag, bezoeker_id) in self._gezien

    def registreer(self, bezoeker_id: str, dag: date):
        self._gezien.add((dag, bezoeker_id))


class DagTicket:
    code: str
    geldig_op: date
    register: Beurtenregister

    def __init__(self, code: str, geldig_op: date):
        self.code = code
        self.geldig_op = geldig_op
        self.register = Beurtenregister()

    def get_aantal_gebruikt(self) -> int:
        return self.register.get_aantal_beurten()

    def probeer_toegang(self, bezoeker_id: str, dag: date) -> bool:
        if dag != self.geldig_op:
            return False

        # Een dagticket mag slechts één keer toegang verlenen.
        if self.get_aantal_gebruikt() >= 1:
            return False

        self.register.registreer(bezoeker_id, dag)
        return True

    def __repr__(self) -> str:
        return f"DagTicket {self.code} voor {self.geldig_op}"


class JaarPas:
    code: str
    eigenaar_id: str
    register: Beurtenregister

    def __init__(self, code: str, eigenaar_id: str):
        self.code = code
        self.eigenaar_id = eigenaar_id
        self.register = Beurtenregister()

    def get_aantal_gebruikt(self) -> int:
        return self.register.get_aantal_beurten()

    def probeer_toegang(self, bezoeker_id: str, dag: date) -> bool:
        if bezoeker_id != self.eigenaar_id:
            return False

        if not self.register.is_gebruikt(bezoeker_id, dag):
            self.register.registreer(bezoeker_id, dag)

        return True

    def __repr__(self) -> str:
        return f"JaarPas {self.code} van {self.eigenaar_id}"


class MultiPass:
    code: str
    max_beurten: int
    register: Beurtenregister

    def __init__(self, code: str, max_beurten: int):
        if max_beurten < 1:
            raise ValueError("Een multipass heeft minstens 1 beurt nodig")

        self.code = code
        self.max_beurten = max_beurten
        self.register = Beurtenregister()

    def get_aantal_gebruikt(self) -> int:
        return self.register.get_aantal_beurten()

    def get_resterend(self) -> int:
        return self.max_beurten - self.get_aantal_gebruikt()

    def probeer_toegang(self, bezoeker_id: str, dag: date) -> bool:
        # Dezelfde bezoeker mag dezelfde dag gratis terugkomen.
        if self.register.is_gebruikt(bezoeker_id, dag):
            return True

        # Geen beurten meer beschikbaar.
        if self.get_resterend() <= 0:
            return False

        # Een nieuwe bezoeker of een nieuw bezoek op een andere dag.
        self.register.registreer(bezoeker_id, dag)
        return True

    def __repr__(self) -> str:
        return f"MultiPass {self.code}: {self.get_aantal_gebruikt()}/{self.max_beurten}"


Pas = DagTicket | JaarPas | MultiPass


class Pretpark:
    klok: Callable[[], datetime]
    passen: dict[str, Pas]
    log: list[tuple[datetime, int]]

    def __init__(self, klok: Callable[[], datetime] = datetime.now):
        self.klok = klok
        self.passen = {}
        self.log = []
        self._binnen: set[str] = set()

    def registreer_pas(self, pas: Pas):
        if pas.code in self.passen:
            raise ValueError(f"Code {pas.code} bestaat al")

        self.passen[pas.code] = pas

    def betreed(self, pas_code: str, bezoeker_id: str) -> bool:
        pas = self.passen.get(pas_code)

        if not pas or not bezoeker_id:
            return False

        if bezoeker_id in self._binnen:
            return False

        nu = self.klok()

        if not pas.probeer_toegang(bezoeker_id, nu.date()):
            return False

        self._binnen.add(bezoeker_id)
        self.log.append((nu, len(self._binnen)))

        return True

    def verlaat(self, bezoeker_id: str) -> bool:
        if bezoeker_id not in self._binnen:
            return False

        self._binnen.remove(bezoeker_id)
        self.log.append((self.klok(), len(self._binnen)))

        return True

    def get_aantal_binnen(self) -> int:
        return len(self._binnen)

    def get_gebruik_per_pas(self) -> dict[str, int]:
        return {
            code: pas.get_aantal_gebruikt()
            for code, pas in self.passen.items()
        }
