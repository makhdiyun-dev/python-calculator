print("================================")
print("   Welcome to Makhdis Burger Palace")
print("================================")

menu = {
    "1": ["Classic Burger", 6.99],
    "2": ["Cheese Burger", 7.99],
    "3": ["Double Burger", 9.99],
    "4": ["Chicken Burger", 8.49],
    "5": ["Veggie Burger", 7.49],
    "6": ["Fries", 3.49],
    "7": ["Soda", 1.99],
    "8": ["Milkshake", 4.99]
}

order = []
total = 0

while True:
    print("\nMenu:")
    for number, item in menu.items():
        print(f"{number}. {item[0]} - ${item[1]:.2f}")

    choice = input("\nEnter item number to order, or 'q' to checkout: ")

    if choice.lower() == "q":
        break

    if choice in menu:
        item_name = menu[choice][0]
        item_price = menu[choice][1]
        order.append(item_name)
        total += item_price
        print(f"{item_name} added to your order.")
    else:
        print("Invalid choice. Please try again.")

print("\n========== Receipt ==========")

if order:
    for item in order:
        print("-", item)

    tax = total * 0.08
    final_total = total + tax

    print("-----------------------------")
    print(f"Subtotal: ${total:.2f}")
    print(f"Tax:      ${tax:.2f}")
    print(f"Total:    ${final_total:.2f}")
else:
    print("No items ordered.")

print("=============================")
print("Thank you for visiting Makhdis Burger Palace!")