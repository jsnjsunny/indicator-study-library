"""Print the disclaimer and point a new reader at the notes."""

from indicator_study.disclaimer import DISCLAIMER_EN, DISCLAIMER_ZH


def main() -> None:
    print(DISCLAIMER_ZH)
    print()
    print(DISCLAIMER_EN)
    print()
    print("中文从 notes/zh/00-start-here.md 读起，然后运行 python examples/run_all.py")
    print("English: start at notes/en/00-start-here.md, then run python examples/run_all.py")


if __name__ == "__main__":
    main()
