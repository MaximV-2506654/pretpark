
from datetime import date, datetime

from pretpark import DagTicket, JaarPas, MultiPass, Pretpark


def main():
    tijd = [datetime(2026, 12, 16, 10, 0)]
    park = Pretpark(klok=lambda: tijd[0])

    park.registreer_pas(DagTicket("D1", date(2026, 12, 16)))
    park.registreer_pas(JaarPas("J1", "Bezoeker4"))
    park.registreer_pas(MultiPass("M1", 3))

    print("--- Happy path ---")

    for bezoeker in ["Bezoeker1", "Bezoeker2", "Bezoeker3"]:
        print(bezoeker, "binnen met M1:", park.betreed("M1", bezoeker))

    park.verlaat("Bezoeker1")
    print("Bezoeker1 terug binnen (gratis):", park.betreed("M1", "Bezoeker1"))
    print("Bezoeker4 met J1:", park.betreed("J1", "Bezoeker4"))
    print("Bezoeker6 met D1:", park.betreed("D1", "Bezoeker6"))
    print("Aantal binnen:", park.get_aantal_binnen())

    print("--- Unhappy path ---")
    print("Bezoeker5 met lege M1 (verwacht False):", park.betreed("M1", "Bezoeker5"))
    print("Bezoeker8 met D1 (2de persoon, False):", park.betreed("D1", "Bezoeker8"))
    print("Bezoeker9 met J1 (niet de eigenaar, False):", park.betreed("J1", "Bezoeker9"))
    print("Onbekende pas (False):", park.betreed("X9", "gert"))
    print("Lege bezoeker (False):", park.betreed("M1", ""))
    print("Bezoeker1 nogmaals binnen (False):", park.betreed("M1", "Bezoeker1"))
    print("Bezoeker7 verlaat zonder binnen te zijn (False):", park.verlaat("Bezoeker7"))
    park.verlaat("Bezoeker6")
    print("Bezoeker6 opnieuw met D1 (False):", park.betreed("D1", "Bezoeker6"))

    try:
        MultiPass("M2", 0)
    except ValueError as fout:
        print("Ongeldige multipass:", fout)

    print("--- Jaarpas onbeperkt gebruiken ---")

    park.verlaat("Bezoeker4")
    print("Bezoeker4 opnieuw met J1:", park.betreed("J1", "Bezoeker4"))

    park.verlaat("Bezoeker4")
    print("Bezoeker4 nogmaals met J1:", park.betreed("J1", "Bezoeker4"))
    print("--- Volgende dag ---")

    park.verlaat("Bezoeker4")

    tijd[0] = datetime(2026, 12, 17, 10, 0)

    print("Bezoeker6 met oud dagticket (False):", park.betreed("D1", "Bezoeker6"))
    print("Bezoeker4 met jaarpas:", park.betreed("J1", "Bezoeker4"))
    print("Gebruik per pas:", park.get_gebruik_per_pas())


if __name__ == "__main__":
    main()
