import argparse


def integer(value: str, minimum: int, maximum: int) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("укажите целое число") from error
    if not minimum <= number <= maximum:
        raise argparse.ArgumentTypeError(f"допустимо от {minimum} до {maximum}")
    return number


def member(value: str) -> tuple[str, int]:
    name, equal, raw = value.partition("=")
    if not equal or not name.strip():
        raise argparse.ArgumentTypeError("формат — имя=вес")
    return name.strip(), integer(raw, 1, 1_000_000)


def divide(amount: int, weights: list[int]) -> list[int]:
    total_weight = sum(weights)
    portions = [divmod(amount * weight, total_weight) for weight in weights]
    shares = [whole for whole, _ in portions]
    remaining = amount - sum(shares)
    order = sorted(range(len(shares)), key=lambda index: -portions[index][1])
    for index in order[:remaining]:
        shares[index] += 1
    return shares


def main() -> int:
    parser = argparse.ArgumentParser(description="Ван-Пис — делёж добычи на корабле.")
    parser.add_argument("amount", type=lambda value: integer(value, 0, 10**12), help="сумма добычи")
    parser.add_argument("--reserve", type=lambda value: integer(value, 0, 100), default=10,
                        help="сколько процентов положить в общую кассу")
    parser.add_argument("--member", action="append", type=member, required=True, metavar="ИМЯ=ВЕС")
    args = parser.parse_args()

    members = args.member
    if len(members) > 100 or len({name.casefold() for name, _ in members}) != len(members):
        parser.error("допустимо до 100 членов экипажа с разными именами")

    reserve = (args.amount * args.reserve + 99) // 100
    available = args.amount - reserve
    shares = divide(available, [weight for _, weight in members])
    print(f"Общая касса — {reserve}. К дележу — {available}.")
    for (name, _), share in zip(members, shares):
        print(f"{name} — {share}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
