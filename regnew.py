import cv2, os

KNOWN_DIR = "known_faces"
os.makedirs(KNOWN_DIR, exist_ok=True)


def list_students():
    files = sorted(f for f in os.listdir(KNOWN_DIR)
                   if f.lower().endswith((".jpg", ".jpeg", ".png")))
    if not files:
        print("No students registered yet.")
    else:
        for i, f in enumerate(files, 1):
            print(f"{i}. {os.path.splitext(f)[0]}")
    return files


def register():
    name = input("Student name: ").strip().replace(" ", "_")
    roll = input("Roll no: ").strip()
    if not name or not roll:
        print("Name and roll no are required.")
        return
    path = os.path.join(KNOWN_DIR, f"{name}_{roll}.jpg")
    if os.path.exists(path):
        if input("Already registered. Overwrite? (y/n): ").lower() != "y":
            return

    cap = cv2.VideoCapture(0)
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Camera not working.")
            break
        cv2.imshow("Register - s = save, q = quit", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("s"):
            cv2.imwrite(path, frame)
            print("Saved", path)
            break
        elif key == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()


def delete():
    files = list_students()
    if not files:
        return
    choice = input("Enter number to delete (or press Enter to cancel): ").strip()
    if not choice.isdigit() or not (1 <= int(choice) <= len(files)):
        print("Cancelled.")
        return
    target = files[int(choice) - 1]
    if input(f"Delete {os.path.splitext(target)[0]}? (y/n): ").lower() == "y":
        os.remove(os.path.join(KNOWN_DIR, target))
        print("Deleted.")


while True:
    print("\n1. Register student\n2. List students\n3. Delete student\n4. Exit")
    option = input("Choose: ").strip()
    if option == "1":
        register()
    elif option == "2":
        list_students()
    elif option == "3":
        delete()
    elif option == "4":
        break
    else:
        print("Invalid option.")