def celsius_to_fahrenheit(c):
    return (c * 9 / 5) + 32

def fahrenheit_to_celsius(f):
    return (f - 32) * 5 / 9

if __name__ == "__main__":
    value = float(input("Temperature: "))
    unit = input("Convert from C or F? ").upper()
    if unit == "C":
        print(celsius_to_fahrenheit(value), "F")
    elif unit == "F":
        print(fahrenheit_to_celsius(value), "C")
    else:
        print("Invalid unit")
