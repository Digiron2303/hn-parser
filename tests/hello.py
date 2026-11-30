from datetime import datetime

name = input("Как тебя зовут? ")
now = datetime.now().strftime("%H:%M:%S")

print(f"Привет, {name}!")
print(f"Сейчас {now}")
