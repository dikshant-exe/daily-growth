def km_to_miles(km):
    return km * 0.621371

def miles_to_km(miles):
    return miles / 0.621371

if __name__ == "__main__":
    value = float(input("Distance: "))
    unit = input("Convert from KM or MI? ").upper()
    if unit == "KM":
        print(km_to_miles(value), "miles")
    elif unit == "MI":
        print(miles_to_km(value), "km")
    else:
        print("Invalid unit")
