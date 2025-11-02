from blockchain import Blockchain

def print_menu():
    print("\nMenu:")
    print("1. Add folder to monitor")
    print("2. List monitored folders")
    print("3. Commit changes")
    print("4. Exit")

def main():
    bc = Blockchain()

    while True:
        print_menu()
        choice = input("Enter choice: ").strip()

        if choice == '1':
            folder = input("Enter folder path to monitor: ").strip()
            bc.add_folder(folder)
        elif choice == '2':
            if bc.monitored_folders:
                print("Monitored folders:")
                for f in bc.monitored_folders:
                    print(f" - " + f)
            else:
                print("No folders monitored yet.")
        elif choice == '3':
            bc.commit()
        elif choice == '4':
            print("Exiting.")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == '__main__':
    main()
