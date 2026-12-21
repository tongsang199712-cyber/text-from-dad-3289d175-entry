import os

LINE = "Sounds good. Also, your left rear tire looks low in that photo. Don't just look at it, check the pressure. The gauge is in your glovebox. - Dad"


def main():
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(LINE)
    os.chmod(path, 0o644)
    print(LINE)


if __name__ == "__main__":
    main()
